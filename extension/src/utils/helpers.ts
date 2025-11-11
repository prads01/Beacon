/**
 * Helper utility functions for Beacon extension
 */

import * as vscode from 'vscode';
import * as path from 'path';

/**
 * Get the current active text editor
 */
export function getActiveEditor(): vscode.TextEditor | undefined {
  return vscode.window.activeTextEditor;
}

/**
 * Get the current workspace folder
 */
export function getWorkspaceFolder(): vscode.WorkspaceFolder | undefined {
  const editor = getActiveEditor();
  if (editor) {
    return vscode.workspace.getWorkspaceFolder(editor.document.uri);
  }
  return vscode.workspace.workspaceFolders?.[0];
}

/**
 * Get the project root path
 */
export function getProjectRoot(): string | undefined {
  return getWorkspaceFolder()?.uri.fsPath;
}

/**
 * Get relative path from project root
 */
export function getRelativePath(absolutePath: string): string {
  const root = getProjectRoot();
  if (root) {
    return path.relative(root, absolutePath);
  }
  return absolutePath;
}

/**
 * Check if a file is supported for analysis
 */
export function isSupportedFile(document: vscode.TextDocument): boolean {
  const supportedLanguages = [
    'javascript',
    'typescript',
    'javascriptreact',
    'typescriptreact',
    'python',
    'java',
    'csharp',
    'cpp',
    'c',
    'go',
    'rust',
    'php',
    'ruby',
    'swift',
    'kotlin'
  ];

  return supportedLanguages.includes(document.languageId);
}

/**
 * Truncate text to a maximum length
 */
export function truncate(text: string, maxLength: number, suffix: string = '...'): string {
  if (text.length <= maxLength) {
    return text;
  }
  return text.substring(0, maxLength - suffix.length) + suffix;
}

/**
 * Debounce a function
 */
export function debounce<T extends (...args: unknown[]) => unknown>(
  func: T,
  wait: number
): (...args: Parameters<T>) => void {
  let timeout: NodeJS.Timeout | undefined;

  return function executedFunction(...args: Parameters<T>) {
    const later = (): void => {
      clearTimeout(timeout);
      func(...args);
    };

    clearTimeout(timeout);
    timeout = setTimeout(later, wait);
  };
}

/**
 * Throttle a function
 */
export function throttle<T extends (...args: unknown[]) => unknown>(
  func: T,
  limit: number
): (...args: Parameters<T>) => void {
  let inThrottle: boolean;

  return function executedFunction(...args: Parameters<T>) {
    if (!inThrottle) {
      func(...args);
      inThrottle = true;
      setTimeout(() => (inThrottle = false), limit);
    }
  };
}

/**
 * Sleep for a specified number of milliseconds
 */
export function sleep(ms: number): Promise<void> {
  return new Promise(resolve => setTimeout(resolve, ms));
}

/**
 * Format a timestamp to a human-readable string
 */
export function formatTimestamp(timestamp: string | Date): string {
  const date = typeof timestamp === 'string' ? new Date(timestamp) : timestamp;
  return date.toLocaleString();
}

/**
 * Get file extension
 */
export function getFileExtension(filePath: string): string {
  return path.extname(filePath).substring(1);
}

/**
 * Convert VSCode position to simple position object
 */
export function positionToObject(position: vscode.Position): { line: number; character: number } {
  return {
    line: position.line,
    character: position.character
  };
}

/**
 * Convert simple position object to VSCode position
 */
export function objectToPosition(obj: { line: number; character: number }): vscode.Position {
  return new vscode.Position(obj.line, obj.character);
}

/**
 * Convert VSCode range to simple range object
 */
export function rangeToObject(range: vscode.Range): {
  start: { line: number; character: number };
  end: { line: number; character: number };
} {
  return {
    start: positionToObject(range.start),
    end: positionToObject(range.end)
  };
}

/**
 * Convert simple range object to VSCode range
 */
export function objectToRange(obj: {
  start: { line: number; character: number };
  end: { line: number; character: number };
}): vscode.Range {
  return new vscode.Range(
    objectToPosition(obj.start),
    objectToPosition(obj.end)
  );
}

/**
 * Get text from a range in a document
 */
export function getTextInRange(document: vscode.TextDocument, range: vscode.Range): string {
  return document.getText(range);
}

/**
 * Get the current selection or word under cursor
 */
export function getCurrentSelection(): string | undefined {
  const editor = getActiveEditor();
  if (!editor) {
    return undefined;
  }

  const selection = editor.selection;
  if (!selection.isEmpty) {
    return editor.document.getText(selection);
  }

  // Get word under cursor
  const wordRange = editor.document.getWordRangeAtPosition(selection.active);
  if (wordRange) {
    return editor.document.getText(wordRange);
  }

  return undefined;
}

/**
 * Calculate percentage
 */
export function calculatePercentage(value: number, total: number): number {
  if (total === 0) {
    return 0;
  }
  return Math.round((value / total) * 100);
}

/**
 * Parse language ID to human-readable name
 */
export function getLanguageName(languageId: string): string {
  const languageMap: Record<string, string> = {
    javascript: 'JavaScript',
    typescript: 'TypeScript',
    javascriptreact: 'JavaScript React',
    typescriptreact: 'TypeScript React',
    python: 'Python',
    java: 'Java',
    csharp: 'C#',
    cpp: 'C++',
    c: 'C',
    go: 'Go',
    rust: 'Rust',
    php: 'PHP',
    ruby: 'Ruby',
    swift: 'Swift',
    kotlin: 'Kotlin'
  };

  return languageMap[languageId] || languageId;
}

/**
 * Escape HTML special characters
 */
export function escapeHtml(text: string): string {
  const map: Record<string, string> = {
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#039;'
  };

  return text.replace(/[&<>"']/g, m => map[m]);
}

/**
 * Check if two positions are equal
 */
export function positionsEqual(a: vscode.Position, b: vscode.Position): boolean {
  return a.line === b.line && a.character === b.character;
}

/**
 * Check if a position is within a range
 */
export function positionInRange(position: vscode.Position, range: vscode.Range): boolean {
  return range.contains(position);
}

/**
 * Retry a function with exponential backoff
 */
export async function retry<T>(
  fn: () => Promise<T>,
  options: {
    maxAttempts?: number;
    initialDelay?: number;
    maxDelay?: number;
    backoffMultiplier?: number;
  } = {}
): Promise<T> {
  const {
    maxAttempts = 3,
    initialDelay = 1000,
    maxDelay = 10000,
    backoffMultiplier = 2
  } = options;

  let lastError: Error;
  let delay = initialDelay;

  for (let attempt = 1; attempt <= maxAttempts; attempt++) {
    try {
      return await fn();
    } catch (error) {
      lastError = error instanceof Error ? error : new Error(String(error));

      if (attempt < maxAttempts) {
        await sleep(delay);
        delay = Math.min(delay * backoffMultiplier, maxDelay);
      }
    }
  }

  throw lastError!;
}

/**
 * Format bytes to human-readable string
 */
export function formatBytes(bytes: number): string {
  if (bytes === 0) {
    return '0 Bytes';
  }

  const k = 1024;
  const sizes = ['Bytes', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));

  return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

/**
 * Format milliseconds to human-readable string
 */
export function formatDuration(ms: number): string {
  if (ms < 1000) {
    return `${ms}ms`;
  }
  if (ms < 60000) {
    return `${(ms / 1000).toFixed(1)}s`;
  }
  const minutes = Math.floor(ms / 60000);
  const seconds = ((ms % 60000) / 1000).toFixed(0);
  return `${minutes}m ${seconds}s`;
}
