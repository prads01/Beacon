/**
 * Beacon Code Assistant - VSCode Extension Entry Point
 */

import * as vscode from 'vscode';
import axios from 'axios';
import { BeaconApiClient } from './services/beaconApiClient';
import { CodeExtractor } from './services/codeExtractorSimple';
import { DiffViewer} from './services/diffViewer';
import { StatusBarManager } from './services/statusBarManager';
import { HistoryViewer } from './services/historyViewer';
import { AutoRefactorManager } from './services/autoRefactorManager';

let apiClient: BeaconApiClient;
let codeExtractor: CodeExtractor;
let diffViewer: DiffViewer;
let statusBar: StatusBarManager;
let historyViewer: HistoryViewer;
let outputChannel: vscode.OutputChannel;
let autoRefactorManager: AutoRefactorManager | undefined;

export function activate(context: vscode.ExtensionContext) {
    outputChannel = vscode.window.createOutputChannel('Beacon');

    const config = vscode.workspace.getConfiguration('beacon');
    const apiEndpoint = config.get<string>('apiEndpoint') || 'http://localhost:8000';
    const loggingEnabled = config.get<boolean>('enableLogging') === true;

    apiClient = new BeaconApiClient(apiEndpoint, outputChannel);
    codeExtractor = new CodeExtractor();
    diffViewer = new DiffViewer(context);
    statusBar = new StatusBarManager();
    historyViewer = new HistoryViewer(apiClient);

    registerCommands(context);

    statusBar.show();
    if (loggingEnabled) {
        outputChannel.appendLine('Beacon Code Assistant activated');
        outputChannel.appendLine(`Connected to backend: ${apiEndpoint}`);
    }

    // Initialize auto-refactor manager (Python-only, triggers configured via settings)
    autoRefactorManager = new AutoRefactorManager(context, apiClient, codeExtractor, diffViewer);

    // Ensure autoRefactorManager is available for future use
    if (autoRefactorManager && loggingEnabled) {
        outputChannel.appendLine('Auto-refactor manager initialized');
    }
}

function registerCommands(context: vscode.ExtensionContext) {
    context.subscriptions.push(
        vscode.commands.registerCommand('beacon.analyzeCode', async () => {
            await analyzeCode();
        })
    );

    context.subscriptions.push(
        vscode.commands.registerCommand('beacon.refactorCode', async () => {
            await refactorCode();
        })
    );

    context.subscriptions.push(
        vscode.commands.registerCommand('beacon.benchmarkCode', async () => {
            vscode.window.showInformationMessage('Benchmarking available via API');
        })
    );

    context.subscriptions.push(
        vscode.commands.registerCommand('beacon.showDashboard', async () => {
            const config = vscode.workspace.getConfiguration('beacon');
            const url = config.get<string>('apiEndpoint')!.replace(':8000', ':5173');
            vscode.env.openExternal(vscode.Uri.parse(url));
        })
    );

    context.subscriptions.push(
        vscode.commands.registerCommand('beacon.showHistory', async () => {
            await historyViewer.showHistory();
        })
    );

    context.subscriptions.push(
        vscode.commands.registerCommand('beacon.configure', async () => {
            await vscode.commands.executeCommand('workbench.action.openSettings', 'beacon');
        })
    );

    context.subscriptions.push(
        vscode.commands.registerCommand('beacon.quickDemo', async () => {
            await quickDemoRefactor();
        })
    );

    // Note: beacon.toggleAutoRefactor and beacon.runAutoScanNow are registered in AutoRefactorManager
}

async function analyzeCode() {
    const editor = vscode.window.activeTextEditor;
    if (!editor) {
        vscode.window.showErrorMessage('No active editor');
        return;
    }

    try {
        statusBar.setAnalyzing();
        const { code, context } = codeExtractor.extractCode(editor);
        const result = await apiClient.analyzeCode(code, context);

        const message = `Complexity: ${result.complexity.cyclomatic_complexity} | Issues: ${result.issues.length}`;
        const action = await vscode.window.showInformationMessage(message, 'Refactor');

        if (action === 'Refactor') {
            await refactorCode();
        }

        statusBar.setSuccess('Analysis complete');
    } catch (error) {
        vscode.window.showErrorMessage(`Analysis failed: ${error}`);
        statusBar.setError('Analysis failed');
    }
}

async function refactorCode() {
    const editor = vscode.window.activeTextEditor;
    if (!editor) {
        vscode.window.showErrorMessage('No active editor');
        return;
    }

    try {
        const config = vscode.workspace.getConfiguration('beacon');
        const goal = await vscode.window.showQuickPick(
            ['readability', 'performance', 'maintainability', 'security', 'best_practices'],
            { placeHolder: 'Select refactoring goal' }
        );

        if (!goal) {
            return;
        }

        statusBar.setRefactoring();

        const { code, context } = codeExtractor.extractCode(editor);
        const result = await apiClient.refactorCode(code, goal, context);

        outputChannel.appendLine(`Confidence: ${(result.confidence_score * 100).toFixed(0)}%`);

        const showDiff = config.get<boolean>('showDiff') !== false;

        if (showDiff) {
            const action = await diffViewer.showDiff(
                code,
                result.refactored_code,
                result.changes_made,
                result.explanation
            );

            if (action === 'apply') {
                applyRefactoring(editor, result.refactored_code);
                statusBar.setSuccess('Refactoring applied');
            } else {
                statusBar.setIdle();
            }
        } else {
            applyRefactoring(editor, result.refactored_code);
            statusBar.setSuccess('Applied');
        }
    } catch (error) {
        vscode.window.showErrorMessage(`Refactoring failed: ${error}`);
        statusBar.setError('Failed');
    }
}

async function quickDemoRefactor() {
    const editor = vscode.window.activeTextEditor;
    if (!editor) {
        vscode.window.showErrorMessage('No active editor');
        return;
    }

    try {
        // Get selected text or current function
        const { code, context } = codeExtractor.extractCode(editor);

        // Show quick pick for goal
        const goal = await vscode.window.showQuickPick(
            [
                { label: 'readability', description: 'Clear names, simple structure' },
                { label: 'performance', description: 'Use built-ins, comprehensions' },
                { label: 'best_practices', description: 'Pythonic idioms, PEP 8' }
            ],
            { placeHolder: 'Quick Demo - Select goal' }
        );

        if (!goal) {
            return;
        }

        statusBar.setCustom('zap', 'Quick Demo', 'Running fast refactor...');

        // Call quick demo endpoint; on failure, fall back to local refactor
        const config = vscode.workspace.getConfiguration('beacon');
        const apiEndpoint = config.get<string>('apiEndpoint') || 'http://localhost:8000';

        let result: any;
        try {
            const response = await axios.post(`${apiEndpoint}/api/quick-demo/refactor`, {
                code: code,
                language: context.language,
                goal: goal.label
            });
            result = response.data;
        } catch (_e) {
            result = localQuickDemoRefactor(code, context.language || 'python', goal.label);
        }

        // Show diff
        const action = await diffViewer.showDiff(
            result.original_code,
            result.refactored_code,
            result.changes_made,
            result.explanation
        );

        if (action === 'apply') {
            applyRefactoring(editor, result.refactored_code);
            statusBar.setSuccess('Quick Demo Complete!');
        } else {
            statusBar.setIdle();
        }

    } catch (error) {
        vscode.window.showErrorMessage(`Quick demo failed: ${error}`);
        statusBar.setError('Demo failed');
    }
}

function localQuickDemoRefactor(code: string, language: string, goal: string) {
    const original = code;
    const changes: string[] = [];

    // Basic, safe-ish normalizations applicable to many languages
    let transformed = code.replace(/\t/g, '    ');
    if (transformed !== code) changes.push('Replaced tabs with 4 spaces');

    // Strip trailing whitespace
    const noTrailing = transformed.split(/\r?\n/).map(l => l.replace(/[ \t]+$/g, '')).join('\n');
    if (noTrailing !== transformed) {
        transformed = noTrailing;
        changes.push('Removed trailing whitespace');
    }

    // Ensure file ends with a newline
    if (!transformed.endsWith('\n')) {
        transformed = transformed + '\n';
        changes.push('Added trailing newline at EOF');
    }

    if ((language || '').toLowerCase() === 'python') {
        // Python-specific small, safe refactors
        const beforePy = transformed;
        transformed = transformed.replace(/==\s*None/g, 'is None');
        if (transformed !== beforePy) changes.push('Replaced == None with is None');

        const beforePy2 = transformed;
        transformed = transformed.replace(/!=\s*None/g, 'is not None');
        if (transformed !== beforePy2) changes.push('Replaced != None with is not None');

        const beforePy3 = transformed;
        transformed = transformed.replace(/range\(\s*0\s*,\s*([^\)]+)\)/g, 'range($1)');
        if (transformed !== beforePy3) changes.push('Simplified range(0, n) to range(n)');
    }

    // If no changes made, still provide a minimal successful response
    if (changes.length === 0) {
        changes.push('No substantial changes; normalized whitespace/newline');
    }

    const explanation = `Local quick demo applied simple ${language} ${goal} tweaks (no backend).`;
    return {
        original_code: original,
        refactored_code: transformed,
        changes_made: changes,
        explanation
    };
}

function applyRefactoring(editor: vscode.TextEditor, refactoredCode: string) {
    editor.edit(editBuilder => {
        const fullRange = new vscode.Range(
            editor.document.positionAt(0),
            editor.document.positionAt(editor.document.getText().length)
        );
        editBuilder.replace(fullRange, refactoredCode);
    });

    vscode.window.showInformationMessage('Refactoring applied!');
}

export function deactivate() {
    outputChannel.appendLine('Beacon deactivated');
    outputChannel.dispose();
    statusBar.dispose();
}
