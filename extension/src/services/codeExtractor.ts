/**
 * Service for extracting code context from the editor
 */

import * as vscode from 'vscode';
import { CodeContext, Position, SurroundingContext } from '../types';
import { ConfigManager } from '../utils/config';
import { logger } from '../utils/logger';
import { getActiveEditor, getProjectRoot, positionToObject } from '../utils/helpers';

/**
 * Code extractor service
 */
export class CodeExtractor {
  /**
   * Extract complete code context from the active editor
   */
  public static extractContext(): CodeContext | undefined {
    const editor = getActiveEditor();
    if (!editor) {
      logger.warn('No active editor found');
      return undefined;
    }

    const document = editor.document;
    const position = editor.selection.active;

    try {
      const context: CodeContext = {
        filePath: document.uri.fsPath,
        language: document.languageId,
        content: this.getContent(document),
        cursorPosition: positionToObject(position),
        selection: this.getSelection(editor),
        surroundingContext: this.getSurroundingContext(document, position),
        metadata: this.getMetadata()
      };

      logger.debug('Code context extracted', {
        filePath: context.filePath,
        language: context.language,
        contentLength: context.content.length
      });

      return context;
    } catch (error) {
      logger.error('Failed to extract code context', error);
      return undefined;
    }
  }

  /**
   * Get file content with size limit
   */
  private static getContent(document: vscode.TextDocument): string {
    const content = document.getText();
    const maxSize = ConfigManager.getMaxContextSize();

    if (content.length > maxSize) {
      logger.warn(`Content truncated from ${content.length} to ${maxSize} characters`);
      return content.substring(0, maxSize);
    }

    return content;
  }

  /**
   * Get selected text if any
   */
  private static getSelection(editor: vscode.TextEditor): string | undefined {
    const selection = editor.selection;
    if (selection.isEmpty) {
      return undefined;
    }

    return editor.document.getText(selection);
  }

  /**
   * Get surrounding code context
   */
  private static getSurroundingContext(
    document: vscode.TextDocument,
    position: vscode.Position
  ): SurroundingContext {
    const contextLines = ConfigManager.getContextLines();
    const currentLine = position.line;

    // Calculate line ranges
    const beforeStart = Math.max(0, currentLine - contextLines);
    const afterEnd = Math.min(document.lineCount - 1, currentLine + contextLines);

    // Extract lines
    const beforeLines: string[] = [];
    for (let i = beforeStart; i < currentLine; i++) {
      beforeLines.push(document.lineAt(i).text);
    }

    const afterLines: string[] = [];
    for (let i = currentLine + 1; i <= afterEnd; i++) {
      afterLines.push(document.lineAt(i).text);
    }

    const currentLineText = document.lineAt(currentLine).text;

    // Try to detect scope (function/class context)
    const scope = this.detectScope(document, position);

    return {
      before: beforeLines.join('\n'),
      after: afterLines.join('\n'),
      currentLine: currentLineText,
      scope
    };
  }

  /**
   * Detect the scope (function/class) containing the cursor
   */
  private static detectScope(
    document: vscode.TextDocument,
    position: vscode.Position
  ): string | undefined {
    const text = document.getText();
    const offset = document.offsetAt(position);

    // Simple regex-based scope detection
    // This is a basic implementation - could be enhanced with proper AST parsing
    const patterns = [
      // JavaScript/TypeScript function
      /(?:function|const|let|var)\s+(\w+)\s*[=\(]/g,
      // Class method
      /(?:public|private|protected)?\s*(\w+)\s*\(/g,
      // Class definition
      /class\s+(\w+)/g,
      // Python function
      /def\s+(\w+)\s*\(/g,
      // Python class
      /class\s+(\w+)\s*:/g
    ];

    let closestScope: { name: string; distance: number } | undefined;

    for (const pattern of patterns) {
      let match;
      while ((match = pattern.exec(text)) !== null) {
        const matchOffset = match.index;
        if (matchOffset < offset) {
          const distance = offset - matchOffset;
          if (!closestScope || distance < closestScope.distance) {
            closestScope = { name: match[1], distance };
          }
        }
      }
    }

    return closestScope?.name;
  }

  /**
   * Get additional metadata
   */
  private static getMetadata(): CodeContext['metadata'] {
    const projectRoot = getProjectRoot();

    return {
      projectRoot,
      gitBranch: this.getGitBranch(),
      dependencies: this.getDependencies()
    };
  }

  /**
   * Get current git branch (if available)
   */
  private static getGitBranch(): string | undefined {
    try {
      const gitExtension = vscode.extensions.getExtension('vscode.git');
      if (!gitExtension) {
        return undefined;
      }

      const git = gitExtension.exports.getAPI(1);
      const repo = git.repositories[0];
      return repo?.state?.HEAD?.name;
    } catch (error) {
      logger.debug('Could not get git branch', error);
      return undefined;
    }
  }

  /**
   * Get project dependencies (basic implementation)
   */
  private static getDependencies(): string[] | undefined {
    // This could be enhanced to read package.json, requirements.txt, etc.
    return undefined;
  }

  /**
   * Extract code at a specific range
   */
  public static extractRange(
    document: vscode.TextDocument,
    range: vscode.Range
  ): string {
    return document.getText(range);
  }

  /**
   * Extract entire function/block at cursor
   */
  public static extractCurrentBlock(): string | undefined {
    const editor = getActiveEditor();
    if (!editor) {
      return undefined;
    }

    const document = editor.document;
    const position = editor.selection.active;

    // Try to find the containing block
    const blockRange = this.findBlockRange(document, position);
    if (!blockRange) {
      return undefined;
    }

    return document.getText(blockRange);
  }

  /**
   * Find the range of the block containing the position
   */
  private static findBlockRange(
    document: vscode.TextDocument,
    position: vscode.Position
  ): vscode.Range | undefined {
    const line = position.line;
    let startLine = line;
    let endLine = line;

    // Simple brace matching - could be enhanced
    let braceCount = 0;
    // Check current line for context
    document.lineAt(line).text;

    // Find opening brace
    for (let i = line; i >= 0; i--) {
      const lineText = document.lineAt(i).text;
      if (lineText.includes('{')) {
        startLine = i;
        braceCount++;
        break;
      }
    }

    // Find closing brace
    for (let i = line; i < document.lineCount; i++) {
      const lineText = document.lineAt(i).text;
      if (lineText.includes('}')) {
        braceCount--;
        if (braceCount === 0) {
          endLine = i;
          break;
        }
      } else if (lineText.includes('{')) {
        braceCount++;
      }
    }

    if (braceCount === 0) {
      return new vscode.Range(
        new vscode.Position(startLine, 0),
        new vscode.Position(endLine, document.lineAt(endLine).text.length)
      );
    }

    return undefined;
  }

  /**
   * Get imports/dependencies from the file
   */
  public static extractImports(document: vscode.TextDocument): string[] {
    const imports: string[] = [];
    const text = document.getText();

    // JavaScript/TypeScript imports
    const jsImportPattern = /import\s+.*?from\s+['"](.+?)['"]/g;
    let match;
    while ((match = jsImportPattern.exec(text)) !== null) {
      imports.push(match[1]);
    }

    // Python imports
    const pyImportPattern = /(?:from\s+(\S+)\s+)?import\s+(.+)/g;
    while ((match = pyImportPattern.exec(text)) !== null) {
      imports.push(match[1] || match[2]);
    }

    return imports;
  }

  /**
   * Extract minimal context for quick analysis
   */
  public static extractMinimalContext(): {
    code: string;
    language: string;
    position: Position;
  } | undefined {
    const editor = getActiveEditor();
    if (!editor) {
      return undefined;
    }

    const selection = editor.selection;
    const code = selection.isEmpty
      ? editor.document.lineAt(selection.active.line).text
      : editor.document.getText(selection);

    return {
      code,
      language: editor.document.languageId,
      position: positionToObject(selection.active)
    };
  }
}
