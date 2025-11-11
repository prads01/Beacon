/**
 * Diff Viewer Service
 *
 * Shows diff between original and refactored code.
 */

import * as vscode from 'vscode';

export class DiffViewer {
    constructor(_context: vscode.ExtensionContext) {
        // Context available for future use
    }

    /**
     * Show diff between original and refactored code
     */
    async showDiff(
        originalCode: string,
        refactoredCode: string,
        changesMade: string[],
        explanation: string
    ): Promise<'apply' | 'cancel'> {
        // Create temporary files for diff
        const originalUri = vscode.Uri.parse(`untitled:Original.tmp`);
        const refactoredUri = vscode.Uri.parse(`untitled:Refactored.tmp`);

        // Open diff editor - documents created for comparison
        await vscode.workspace.openTextDocument(originalUri);
        await vscode.workspace.openTextDocument(refactoredUri);

        const originalEdit = new vscode.WorkspaceEdit();
        originalEdit.insert(originalUri, new vscode.Position(0, 0), originalCode);
        await vscode.workspace.applyEdit(originalEdit);

        const refactoredEdit = new vscode.WorkspaceEdit();
        refactoredEdit.insert(refactoredUri, new vscode.Position(0, 0), refactoredCode);
        await vscode.workspace.applyEdit(refactoredEdit);

        // Show diff
        await vscode.commands.executeCommand(
            'vscode.diff',
            originalUri,
            refactoredUri,
            'Beacon Refactoring: Original ↔ Refactored'
        );

        // Show changes panel
        const changesText = this.formatChanges(changesMade, explanation);
        const panel = vscode.window.createWebviewPanel(
            'beaconRefactorChanges',
            'Refactoring Changes',
            vscode.ViewColumn.Two,
            { enableScripts: true }
        );

        panel.webview.html = this.getChangesHtml(changesText);

        // Wait for user decision
        return new Promise((resolve) => {
            const action = vscode.window.showInformationMessage(
                'Apply refactoring?',
                { modal: true },
                'Apply',
                'Cancel'
            );

            action.then(result => {
                panel.dispose();
                if (result === 'Apply') {
                    resolve('apply');
                } else {
                    resolve('cancel');
                }
            });
        });
    }

    /**
     * Format changes list
     */
    private formatChanges(changes: string[], explanation: string): string {
        let text = '## Changes Made:\n\n';
        changes.forEach((change, index) => {
            text += `${index + 1}. ${change}\n`;
        });
        text += `\n## Explanation:\n\n${explanation}`;
        return text;
    }

    /**
     * Get HTML for changes panel
     */
    private getChangesHtml(changesText: string): string {
        return `
<!DOCTYPE html>
<html>
<head>
    <style>
        body {
            font-family: var(--vscode-font-family);
            padding: 20px;
            color: var(--vscode-foreground);
            background-color: var(--vscode-editor-background);
        }
        h2 {
            color: var(--vscode-textLink-foreground);
            border-bottom: 1px solid var(--vscode-panel-border);
            padding-bottom: 8px;
        }
        ul {
            padding-left: 20px;
        }
        li {
            margin: 8px 0;
            line-height: 1.5;
        }
        .explanation {
            background: var(--vscode-textBlockQuote-background);
            border-left: 4px solid var(--vscode-textLink-foreground);
            padding: 12px;
            margin-top: 16px;
        }
    </style>
</head>
<body>
    <pre>${changesText}</pre>
</body>
</html>
        `;
    }
}
