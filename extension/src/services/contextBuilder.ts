/**
 * Service for building enriched code context
 * Gathers imports, function definitions, and related code
 */

import * as vscode from 'vscode';
import { logger } from '../utils/logger';
import { getActiveEditor } from '../utils/helpers';

/**
 * Enhanced code context
 */
export interface EnrichedContext {
  imports: ImportInfo[];
  functions: FunctionInfo[];
  classes: ClassInfo[];
  variables: VariableInfo[];
  relatedFiles: string[];
}

export interface ImportInfo {
  module: string;
  items: string[];
  line: number;
}

export interface FunctionInfo {
  name: string;
  parameters: string[];
  startLine: number;
  endLine: number;
  isAsync: boolean;
}

export interface ClassInfo {
  name: string;
  methods: string[];
  properties: string[];
  startLine: number;
  endLine: number;
}

export interface VariableInfo {
  name: string;
  type?: string;
  line: number;
  scope: 'global' | 'local';
}

/**
 * Context builder service
 */
export class ContextBuilder {
  /**
   * Build enriched context from the current editor
   */
  public static async buildEnrichedContext(): Promise<EnrichedContext | undefined> {
    const editor = getActiveEditor();
    if (!editor) {
      return undefined;
    }

    const document = editor.document;

    try {
      const context: EnrichedContext = {
        imports: this.extractImports(document),
        functions: this.extractFunctions(document),
        classes: this.extractClasses(document),
        variables: this.extractVariables(document),
        relatedFiles: await this.findRelatedFiles(document)
      };

      logger.debug('Enriched context built', {
        imports: context.imports.length,
        functions: context.functions.length,
        classes: context.classes.length
      });

      return context;
    } catch (error) {
      logger.error('Failed to build enriched context', error);
      return undefined;
    }
  }

  /**
   * Extract import statements
   */
  private static extractImports(document: vscode.TextDocument): ImportInfo[] {
    const imports: ImportInfo[] = [];
    const text = document.getText();
    const language = document.languageId;

    if (language === 'javascript' || language === 'typescript' ||
        language === 'javascriptreact' || language === 'typescriptreact') {
      // ES6 imports
      const importPattern = /import\s+(?:{([^}]+)}|(\w+))\s+from\s+['"]([^'"]+)['"]/g;
      let match;
      while ((match = importPattern.exec(text)) !== null) {
        const items = match[1]
          ? match[1].split(',').map(s => s.trim())
          : [match[2]];
        imports.push({
          module: match[3],
          items,
          line: this.getLineNumber(text, match.index)
        });
      }

      // CommonJS requires
      const requirePattern = /(?:const|let|var)\s+(?:{([^}]+)}|(\w+))\s*=\s*require\(['"]([^'"]+)['"]\)/g;
      while ((match = requirePattern.exec(text)) !== null) {
        const items = match[1]
          ? match[1].split(',').map(s => s.trim())
          : [match[2]];
        imports.push({
          module: match[3],
          items,
          line: this.getLineNumber(text, match.index)
        });
      }
    } else if (language === 'python') {
      // Python imports
      const importPattern = /(?:from\s+(\S+)\s+)?import\s+(.+)/g;
      let match;
      while ((match = importPattern.exec(text)) !== null) {
        const module = match[1] || match[2].split(',')[0].trim();
        const items = match[2].split(',').map(s => s.trim());
        imports.push({
          module,
          items,
          line: this.getLineNumber(text, match.index)
        });
      }
    }

    return imports;
  }

  /**
   * Extract function definitions
   */
  private static extractFunctions(document: vscode.TextDocument): FunctionInfo[] {
    const functions: FunctionInfo[] = [];
    const text = document.getText();
    const language = document.languageId;

    if (language === 'javascript' || language === 'typescript' ||
        language === 'javascriptreact' || language === 'typescriptreact') {
      // Regular functions
      const funcPattern = /(async\s+)?function\s+(\w+)\s*\(([^)]*)\)/g;
      let match;
      while ((match = funcPattern.exec(text)) !== null) {
        functions.push({
          name: match[2],
          parameters: this.parseParameters(match[3]),
          startLine: this.getLineNumber(text, match.index),
          endLine: this.findFunctionEnd(text, match.index),
          isAsync: !!match[1]
        });
      }

      // Arrow functions
      const arrowPattern = /(?:const|let|var)\s+(\w+)\s*=\s*(async\s+)?\(([^)]*)\)\s*=>/g;
      while ((match = arrowPattern.exec(text)) !== null) {
        functions.push({
          name: match[1],
          parameters: this.parseParameters(match[3]),
          startLine: this.getLineNumber(text, match.index),
          endLine: this.findFunctionEnd(text, match.index),
          isAsync: !!match[2]
        });
      }
    } else if (language === 'python') {
      // Python functions
      const funcPattern = /(async\s+)?def\s+(\w+)\s*\(([^)]*)\)/g;
      let match;
      while ((match = funcPattern.exec(text)) !== null) {
        functions.push({
          name: match[2],
          parameters: this.parseParameters(match[3]),
          startLine: this.getLineNumber(text, match.index),
          endLine: this.findPythonFunctionEnd(document, this.getLineNumber(text, match.index)),
          isAsync: !!match[1]
        });
      }
    }

    return functions;
  }

  /**
   * Extract class definitions
   */
  private static extractClasses(document: vscode.TextDocument): ClassInfo[] {
    const classes: ClassInfo[] = [];
    const text = document.getText();
    const language = document.languageId;

    if (language === 'javascript' || language === 'typescript' ||
        language === 'javascriptreact' || language === 'typescriptreact') {
      const classPattern = /class\s+(\w+)(?:\s+extends\s+\w+)?\s*{([^}]*)}/g;
      let match;
      while ((match = classPattern.exec(text)) !== null) {
        const body = match[2];
        const methods = this.extractClassMethods(body);
        const properties = this.extractClassProperties(body);

        classes.push({
          name: match[1],
          methods,
          properties,
          startLine: this.getLineNumber(text, match.index),
          endLine: this.findBlockEnd(text, match.index)
        });
      }
    } else if (language === 'python') {
      const classPattern = /class\s+(\w+)(?:\([^)]*\))?:/g;
      let match;
      while ((match = classPattern.exec(text)) !== null) {
        const startLine = this.getLineNumber(text, match.index);
        const endLine = this.findPythonClassEnd(document, startLine);
        const body = this.getTextBetweenLines(document, startLine, endLine);
        const methods = this.extractPythonMethods(body);

        classes.push({
          name: match[1],
          methods,
          properties: [],
          startLine,
          endLine
        });
      }
    }

    return classes;
  }

  /**
   * Extract variable declarations
   */
  private static extractVariables(document: vscode.TextDocument): VariableInfo[] {
    const variables: VariableInfo[] = [];
    const text = document.getText();
    const language = document.languageId;

    if (language === 'javascript' || language === 'typescript' ||
        language === 'javascriptreact' || language === 'typescriptreact') {
      const varPattern = /(?:const|let|var)\s+(\w+)(?:\s*:\s*(\w+))?/g;
      let match;
      while ((match = varPattern.exec(text)) !== null) {
        variables.push({
          name: match[1],
          type: match[2],
          line: this.getLineNumber(text, match.index),
          scope: this.determineScope(text, match.index)
        });
      }
    }

    return variables;
  }

  /**
   * Find related files based on imports
   */
  private static async findRelatedFiles(document: vscode.TextDocument): Promise<string[]> {
    const relatedFiles: string[] = [];
    const imports = this.extractImports(document);
    const workspaceFolder = vscode.workspace.getWorkspaceFolder(document.uri);

    if (!workspaceFolder) {
      return relatedFiles;
    }

    for (const importInfo of imports) {
      // Convert import path to file path
      if (importInfo.module.startsWith('.')) {
        // Relative import
        const basePath = vscode.Uri.joinPath(
          document.uri,
          '..',
          importInfo.module
        );

        // Try different extensions
        for (const ext of ['.ts', '.js', '.tsx', '.jsx', '.py']) {
          const filePath = basePath.fsPath + ext;
          try {
            await vscode.workspace.fs.stat(vscode.Uri.file(filePath));
            relatedFiles.push(filePath);
            break;
          } catch {
            // File doesn't exist, try next extension
          }
        }
      }
    }

    return relatedFiles;
  }

  // Helper methods

  private static getLineNumber(text: string, offset: number): number {
    return text.substring(0, offset).split('\n').length - 1;
  }

  private static parseParameters(params: string): string[] {
    if (!params.trim()) {
      return [];
    }
    return params.split(',').map(p => p.trim().split(/[=:]/)[0].trim());
  }

  private static findFunctionEnd(text: string, startOffset: number): number {
    let braceCount = 0;
    let inFunction = false;

    for (let i = startOffset; i < text.length; i++) {
      if (text[i] === '{') {
        braceCount++;
        inFunction = true;
      } else if (text[i] === '}') {
        braceCount--;
        if (inFunction && braceCount === 0) {
          return this.getLineNumber(text, i);
        }
      }
    }

    return this.getLineNumber(text, startOffset) + 10; // Default fallback
  }

  private static findPythonFunctionEnd(document: vscode.TextDocument, startLine: number): number {
    const startIndent = this.getIndentation(document.lineAt(startLine).text);

    for (let i = startLine + 1; i < document.lineCount; i++) {
      const line = document.lineAt(i).text;
      if (line.trim() && this.getIndentation(line) <= startIndent) {
        return i - 1;
      }
    }

    return document.lineCount - 1;
  }

  private static findPythonClassEnd(document: vscode.TextDocument, startLine: number): number {
    return this.findPythonFunctionEnd(document, startLine);
  }

  private static findBlockEnd(text: string, startOffset: number): number {
    return this.findFunctionEnd(text, startOffset);
  }

  private static getIndentation(line: string): number {
    const match = line.match(/^(\s*)/);
    return match ? match[1].length : 0;
  }

  private static getTextBetweenLines(document: vscode.TextDocument, startLine: number, endLine: number): string {
    const range = new vscode.Range(
      new vscode.Position(startLine, 0),
      new vscode.Position(endLine, document.lineAt(endLine).text.length)
    );
    return document.getText(range);
  }

  private static extractClassMethods(classBody: string): string[] {
    const methods: string[] = [];
    const methodPattern = /(?:async\s+)?(\w+)\s*\([^)]*\)\s*{/g;
    let match;
    while ((match = methodPattern.exec(classBody)) !== null) {
      if (match[1] !== 'constructor') {
        methods.push(match[1]);
      }
    }
    return methods;
  }

  private static extractClassProperties(classBody: string): string[] {
    const properties: string[] = [];
    const propPattern = /(?:public|private|protected)?\s+(\w+)(?:\s*:\s*\w+)?(?:\s*=)?/g;
    let match;
    while ((match = propPattern.exec(classBody)) !== null) {
      properties.push(match[1]);
    }
    return properties;
  }

  private static extractPythonMethods(classBody: string): string[] {
    const methods: string[] = [];
    const methodPattern = /def\s+(\w+)\s*\(/g;
    let match;
    while ((match = methodPattern.exec(classBody)) !== null) {
      if (match[1] !== '__init__') {
        methods.push(match[1]);
      }
    }
    return methods;
  }

  private static determineScope(text: string, offset: number): 'global' | 'local' {
    const beforeText = text.substring(0, offset);
    const functionMatch = beforeText.match(/function\s+\w+\s*\([^)]*\)\s*{[^}]*$/);
    return functionMatch ? 'local' : 'global';
  }
}
