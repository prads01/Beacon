/**
 * Simple Code Extractor
 *
 * Extracts code and context from VS Code editor for Beacon API.
 */

import * as vscode from 'vscode';

export interface CodeContext {
    language: string;
    file_path?: string;
    framework?: string;
    dependencies?: string[];
}

export interface ExtractedCode {
    code: string;
    context: CodeContext;
}

export class CodeExtractor {
    /**
     * Extract code and context from active editor
     */
    extractCode(editor: vscode.TextEditor): ExtractedCode {
        const document = editor.document;
        const selection = editor.selection;

        // Get code (selected text or entire document)
        const code = selection.isEmpty
            ? document.getText()
            : document.getText(selection);

        // Detect language
        const language = this.mapLanguageId(document.languageId);

        // Build context
        const context: CodeContext = {
            language,
            file_path: this.getRelativeFilePath(document.uri),
            framework: this.detectFramework(document),
            dependencies: this.detectDependencies(document)
        };

        return { code, context };
    }

    /**
     * Map VSCode language ID to Beacon language
     */
    private mapLanguageId(languageId: string): string {
        const languageMap: { [key: string]: string } = {
            'javascript': 'javascript',
            'typescript': 'typescript',
            'python': 'python',
            'java': 'java',
            'cpp': 'cpp',
            'c': 'c',
            'csharp': 'csharp',
            'go': 'go',
            'rust': 'rust',
            'ruby': 'ruby',
            'php': 'php'
        };

        return languageMap[languageId] || languageId;
    }

    /**
     * Get relative file path
     */
    private getRelativeFilePath(uri: vscode.Uri): string | undefined {
        const workspaceFolder = vscode.workspace.getWorkspaceFolder(uri);
        if (!workspaceFolder) {
            return uri.fsPath;
        }

        return vscode.workspace.asRelativePath(uri);
    }

    /**
     * Detect framework from file content
     */
    private detectFramework(document: vscode.TextDocument): string | undefined {
        const text = document.getText();
        const firstLines = text.split('\n').slice(0, 50).join('\n');

        // Python frameworks
        if (firstLines.includes('from fastapi') || firstLines.includes('import fastapi')) {
            return 'FastAPI';
        }
        if (firstLines.includes('from flask') || firstLines.includes('import flask')) {
            return 'Flask';
        }
        if (firstLines.includes('from django') || firstLines.includes('import django')) {
            return 'Django';
        }

        // JavaScript/TypeScript frameworks
        if (firstLines.includes('from \'react\'') || firstLines.includes('from "react"')) {
            return 'React';
        }
        if (firstLines.includes('@angular')) {
            return 'Angular';
        }
        if (firstLines.includes('from \'vue\'') || firstLines.includes('from "vue"')) {
            return 'Vue';
        }
        if (firstLines.includes('from \'express\'') || firstLines.includes('from "express"')) {
            return 'Express';
        }
        if (firstLines.includes('from \'next\'') || firstLines.includes('from "next"')) {
            return 'Next.js';
        }

        return undefined;
    }

    /**
     * Detect dependencies from imports
     */
    private detectDependencies(document: vscode.TextDocument): string[] {
        const text = document.getText();
        const dependencies: Set<string> = new Set();

        // Python imports
        const pythonImportRegex = /(?:from|import)\s+([a-zA-Z0-9_]+)/g;
        let match;
        while ((match = pythonImportRegex.exec(text)) !== null) {
            dependencies.add(match[1]);
        }

        // JavaScript/TypeScript imports
        const jsImportRegex = /(?:import|require)\s*\(?['"]([^'"]+)['"]/g;
        while ((match = jsImportRegex.exec(text)) !== null) {
            const dep = match[1];
            // Only include package names (not relative imports)
            if (!dep.startsWith('.') && !dep.startsWith('/')) {
                dependencies.add(dep.split('/')[0]);
            }
        }

        return Array.from(dependencies).slice(0, 20); // Limit to 20 dependencies
    }
}
