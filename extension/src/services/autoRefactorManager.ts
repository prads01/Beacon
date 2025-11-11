import * as vscode from 'vscode';
import { BeaconApiClient, AnalyzeResponse } from './beaconApiClient';
import { CodeExtractor } from './codeExtractorSimple';
import { DiffViewer } from './diffViewer';
import { ConfigManager } from '../utils/config';
import { IdleDetector } from './idleDetector';
import { FunctionChangeDetector } from './functionChangeDetector';

type TriggerType = 'onSave' | 'idle';

export class AutoRefactorManager {
  private context: vscode.ExtensionContext;
  private api: BeaconApiClient;
  private extractor: CodeExtractor;
  private diffViewer: DiffViewer;
  private idle?: IdleDetector;
  private statusItem: vscode.StatusBarItem;
  private enabled: boolean = false;
  private ignoreNextSaveFor?: string;
  private lastSnapshot: Map<string, string> = new Map();
  private lastRunAt: Map<string, number> = new Map();
  private cooldownMs = 10000; // avoid hammering

  constructor(context: vscode.ExtensionContext, api: BeaconApiClient, extractor: CodeExtractor, diffViewer: DiffViewer) {
    this.context = context;
    this.api = api;
    this.extractor = extractor;
    this.diffViewer = diffViewer;

    this.statusItem = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Right, 101);
    this.statusItem.command = 'beacon.toggleAutoRefactor';
    this.updateStatusItem();
    this.statusItem.show();

    // Listeners
    this.context.subscriptions.push(
      vscode.workspace.onDidSaveTextDocument(async (doc) => {
        if (!this.enabled) return;
        if (this.ignoreNextSaveFor && doc.uri.fsPath === this.ignoreNextSaveFor) {
          this.ignoreNextSaveFor = undefined;
          return;
        }
        await this.handleTrigger('onSave', doc);
      })
    );

    if (ConfigManager.isIdleDetectionEnabled()) {
      this.idle = new IdleDetector();
      this.context.subscriptions.push(
        this.idle.onIdleDetected(async () => {
          if (!this.enabled) return;
          const editor = vscode.window.activeTextEditor;
          if (!editor) return;
          await this.handleTrigger('idle', editor.document);
        })
      );
    }

    // Commands
    this.context.subscriptions.push(
      vscode.commands.registerCommand('beacon.toggleAutoRefactor', async () => {
        await this.toggle();
      }),
      vscode.commands.registerCommand('beacon.runAutoScanNow', async () => {
        const editor = vscode.window.activeTextEditor;
        if (editor) await this.handleTrigger('onSave', editor.document);
      })
    );

    // Initial state
    this.enabled = ConfigManager.get<boolean>('autoRefactor.enabled', false);
    this.updateStatusItem();

    // Track initial snapshot
    const ed = vscode.window.activeTextEditor;
    if (ed) this.lastSnapshot.set(ed.document.uri.fsPath, ed.document.getText());
  }

  private updateStatusItem() {
    this.statusItem.text = this.enabled ? '$(zap) Auto: On' : '$(circle-slash) Auto: Off';
    this.statusItem.tooltip = 'Toggle automatic Python refactor checks';
  }

  private async toggle() {
    this.enabled = !this.enabled;
    await ConfigManager.set('autoRefactor.enabled', this.enabled, false);
    this.updateStatusItem();
    vscode.window.setStatusBarMessage(this.enabled ? 'Beacon Auto Refactor: On' : 'Beacon Auto Refactor: Off', 2000);
  }

  private shouldTriggerFor(doc: vscode.TextDocument, trigger: TriggerType): boolean {
    const cfgTrigger = ConfigManager.get<string>('autoRefactor.trigger', 'both');
    if (cfgTrigger !== 'both' && cfgTrigger !== trigger) return false;
    if (doc.languageId !== 'python' && !doc.uri.fsPath.endsWith('.py')) return false;
    // Cooldown per file
    const last = this.lastRunAt.get(doc.uri.fsPath) || 0;
    if (Date.now() - last < this.cooldownMs && trigger === 'idle') return false;
    return true;
  }

  private getGoal(): string {
    return vscode.workspace.getConfiguration('beacon').get<string>('refactoringGoal', 'readability');
  }

  private async handleTrigger(trigger: TriggerType, doc: vscode.TextDocument) {
    if (!this.shouldTriggerFor(doc, trigger)) return;

    const editor = vscode.window.visibleTextEditors.find(e => e.document === doc) || vscode.window.activeTextEditor;
    if (!editor || editor.document !== doc) return;

    const maxSize = ConfigManager.getMaxContextSize();
    const currentText = doc.getText();
    if (currentText.length > 500000 || doc.lineCount > 10000) {
      // Hard cap to avoid huge files
      return;
    }

    const prev = this.lastSnapshot.get(doc.uri.fsPath);
    const functionJustImplemented = FunctionChangeDetector.hasNewImplementations(prev, currentText);

    const { code, context } = this.extractor.extractCode(editor);
    // Force Python in context
    (context as any).language = 'python';

    // Respect max context size for request body
    const payloadCode = code.length > maxSize ? code.slice(0, maxSize) : code;

    let analysis: AnalyzeResponse | undefined;
    try {
      analysis = await this.api.analyzeCode(payloadCode, context as any);
    } catch (e) {
      return;
    }

    const threshold = ConfigManager.get<number>('autoRefactor.complexityThreshold', 10);
    const complexEnough = (analysis?.complexity?.cyclomatic_complexity ?? 0) >= threshold;

    if (!complexEnough && !functionJustImplemented) {
      this.lastSnapshot.set(doc.uri.fsPath, currentText);
      return;
    }

    // Proceed to refactor
    try {
      const result = await this.api.refactorCode(payloadCode, this.getGoal(), context as any);
      if (!result || !result.refactored_code) return;
      if (result.refactored_code === result.original_code) {
        // No difference
        this.lastSnapshot.set(doc.uri.fsPath, currentText);
        return;
      }

      const mode = ConfigManager.get<string>('autoRefactor.mode', 'autoApplyIfBetter');
      const before = result.complexity_before?.cyclomatic_complexity ?? Number.MAX_SAFE_INTEGER;
      const after = result.complexity_after?.cyclomatic_complexity ?? Number.MAX_SAFE_INTEGER;
      const improved = after < before;

      if (mode === 'autoApplyIfBetter' && improved) {
        await this.applyRefactoring(editor, result.refactored_code);
      } else {
        // Suggest via diff
        const action = await this.diffViewer.showDiff(
          result.original_code,
          result.refactored_code,
          result.changes_made || [],
          result.explanation || 'Refactoring suggestion'
        );
        if (action === 'apply') {
          await this.applyRefactoring(editor, result.refactored_code);
        }
      }
    } finally {
      this.lastSnapshot.set(doc.uri.fsPath, editor.document.getText());
      this.lastRunAt.set(doc.uri.fsPath, Date.now());
    }
  }

  private async applyRefactoring(editor: vscode.TextEditor, newCode: string) {
    const doc = editor.document;
    this.ignoreNextSaveFor = doc.uri.fsPath;
    await editor.edit(editBuilder => {
      const fullRange = new vscode.Range(doc.positionAt(0), doc.positionAt(doc.getText().length));
      editBuilder.replace(fullRange, newCode);
    });
  }
}

