/**
 * History Viewer Service
 *
 * Shows refactoring history from Firebase.
 */

import * as vscode from 'vscode';
import { BeaconApiClient, HistoryEntry } from './beaconApiClient';

export class HistoryViewer {
    private apiClient: BeaconApiClient;

    constructor(apiClient: BeaconApiClient) {
        this.apiClient = apiClient;
    }

    /**
     * Show refactoring history
     */
    async showHistory() {
        try {
            // Show loading
            await vscode.window.withProgress({
                location: vscode.ProgressLocation.Notification,
                title: 'Loading refactoring history...',
                cancellable: false
            }, async () => {
                const history = await this.apiClient.getHistory(100);

                if (history.length === 0) {
                    vscode.window.showInformationMessage('No refactoring history found');
                    return;
                }

                // Show history in webview panel
                const panel = vscode.window.createWebviewPanel(
                    'beaconHistory',
                    'Beacon Refactoring History',
                    vscode.ViewColumn.One,
                    {
                        enableScripts: true
                    }
                );

                panel.webview.html = this.getHistoryHtml(history);

                // Handle messages from webview
                panel.webview.onDidReceiveMessage(
                    async message => {
                        if (message.command === 'viewDetails') {
                            await this.showHistoryDetails(message.id);
                        } else if (message.command === 'deleteEntry') {
                            await this.deleteHistoryEntry(message.id, panel);
                        }
                    }
                );
            });
        } catch (error) {
            const errorMsg = error instanceof Error ? error.message : 'Unknown error';
            vscode.window.showErrorMessage(`Failed to load history: ${errorMsg}`);
        }
    }

    /**
     * Show detailed view of a history entry
     */
    private async showHistoryDetails(docId: string) {
        try {
            const entry = await this.apiClient.getHistoryEntry(docId);

            const panel = vscode.window.createWebviewPanel(
                'beaconHistoryDetail',
                `Refactoring: ${entry.metadata.language} - ${entry.goal}`,
                vscode.ViewColumn.Two,
                { enableScripts: true }
            );

            panel.webview.html = this.getDetailHtml(entry);
        } catch (error) {
            const errorMsg = error instanceof Error ? error.message : 'Unknown error';
            vscode.window.showErrorMessage(`Failed to load entry: ${errorMsg}`);
        }
    }

    /**
     * Delete a history entry
     */
    private async deleteHistoryEntry(docId: string, _panel: vscode.WebviewPanel) {
        const confirm = await vscode.window.showWarningMessage(
            'Delete this refactoring from history?',
            { modal: true },
            'Delete',
            'Cancel'
        );

        if (confirm === 'Delete') {
            try {
                await this.apiClient.deleteHistoryEntry(docId);
                vscode.window.showInformationMessage('Entry deleted');
                // Refresh the panel
                await this.showHistory();
            } catch (error) {
                const errorMsg = error instanceof Error ? error.message : 'Unknown error';
                vscode.window.showErrorMessage(`Failed to delete: ${errorMsg}`);
            }
        }
    }

    /**
     * Generate HTML for history list
     */
    private getHistoryHtml(history: HistoryEntry[]): string {
        const rows = history.map(entry => `
            <tr>
                <td>${new Date(entry.metadata.timestamp).toLocaleString()}</td>
                <td><span class="badge">${entry.metadata.language}</span></td>
                <td><span class="badge">${entry.goal}</span></td>
                <td>${(entry.scores.confidence * 100).toFixed(0)}%</td>
                <td>${entry.scores.complexity_improvement.toFixed(1)}</td>
                <td>
                    <button onclick="viewDetails('${entry.id}')">View</button>
                    <button onclick="deleteEntry('${entry.id}')">Delete</button>
                </td>
            </tr>
        `).join('');

        return `
<!DOCTYPE html>
<html>
<head>
    <style>
        body {
            font-family: var(--vscode-font-family);
            padding: 20px;
            color: var(--vscode-foreground);
        }
        h1 {
            color: var(--vscode-textLink-foreground);
        }
        table {
            width: 100%;
            border-collapse: collapse;
        }
        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid var(--vscode-panel-border);
        }
        th {
            background: var(--vscode-editor-background);
            font-weight: bold;
        }
        tr:hover {
            background: var(--vscode-list-hoverBackground);
        }
        .badge {
            background: var(--vscode-badge-background);
            color: var(--vscode-badge-foreground);
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 0.9em;
        }
        button {
            background: var(--vscode-button-background);
            color: var(--vscode-button-foreground);
            border: none;
            padding: 6px 12px;
            cursor: pointer;
            margin: 0 4px;
            border-radius: 4px;
        }
        button:hover {
            background: var(--vscode-button-hoverBackground);
        }
    </style>
</head>
<body>
    <h1>Refactoring History (${history.length} entries)</h1>
    <table>
        <thead>
            <tr>
                <th>Timestamp</th>
                <th>Language</th>
                <th>Goal</th>
                <th>Confidence</th>
                <th>Complexity Δ</th>
                <th>Actions</th>
            </tr>
        </thead>
        <tbody>
            ${rows}
        </tbody>
    </table>
    <script>
        const vscode = acquireVsCodeApi();
        function viewDetails(id) {
            vscode.postMessage({ command: 'viewDetails', id: id });
        }
        function deleteEntry(id) {
            vscode.postMessage({ command: 'deleteEntry', id: id });
        }
    </script>
</body>
</html>
        `;
    }

    /**
     * Generate HTML for entry details
     */
    private getDetailHtml(entry: HistoryEntry): string {
        return `
<!DOCTYPE html>
<html>
<head>
    <style>
        body {
            font-family: var(--vscode-font-family);
            padding: 20px;
            color: var(--vscode-foreground);
        }
        h2 {
            color: var(--vscode-textLink-foreground);
            border-bottom: 1px solid var(--vscode-panel-border);
            padding-bottom: 8px;
        }
        .code-block {
            background: var(--vscode-textBlockQuote-background);
            border: 1px solid var(--vscode-panel-border);
            padding: 12px;
            margin: 12px 0;
            border-radius: 4px;
            overflow-x: auto;
        }
        pre {
            margin: 0;
            font-family: var(--vscode-editor-font-family);
        }
        .metric {
            margin: 8px 0;
        }
        .metric-label {
            font-weight: bold;
            display: inline-block;
            width: 200px;
        }
        ul {
            padding-left: 20px;
        }
        li {
            margin: 6px 0;
        }
    </style>
</head>
<body>
    <h1>Refactoring Details</h1>

    <div class="metric">
        <span class="metric-label">Language:</span> ${entry.metadata.language}
    </div>
    <div class="metric">
        <span class="metric-label">Goal:</span> ${entry.goal}
    </div>
    <div class="metric">
        <span class="metric-label">File:</span> ${entry.metadata.file_path || 'N/A'}
    </div>
    <div class="metric">
        <span class="metric-label">Timestamp:</span> ${new Date(entry.metadata.timestamp).toLocaleString()}
    </div>

    <h2>Scores</h2>
    <div class="metric">
        <span class="metric-label">Confidence:</span> ${(entry.scores.confidence * 100).toFixed(0)}%
    </div>
    <div class="metric">
        <span class="metric-label">Complexity Improvement:</span> ${entry.scores.complexity_improvement.toFixed(1)}
    </div>
    <div class="metric">
        <span class="metric-label">Maintainability Improvement:</span> ${entry.scores.maintainability_improvement.toFixed(1)}
    </div>

    <h2>Original Code</h2>
    <div class="code-block">
        <pre>${escapeHtml(entry.original_code)}</pre>
    </div>

    <h2>Refactored Code</h2>
    <div class="code-block">
        <pre>${escapeHtml(entry.refactored_code)}</pre>
    </div>

    <h2>Changes Made</h2>
    <ul>
        ${entry.changes_made.map(change => `<li>${escapeHtml(change)}</li>`).join('')}
    </ul>

    <h2>Explanation</h2>
    <p>${escapeHtml(entry.explanation)}</p>

    <script>
        function escapeHtml(text) {
            const map = {
                '&': '&amp;',
                '<': '&lt;',
                '>': '&gt;',
                '"': '&quot;',
                "'": '&#039;'
            };
            return text.replace(/[&<>"']/g, m => map[m]);
        }
    </script>
</body>
</html>
        `;
    }
}

function escapeHtml(text: string): string {
    const map: { [key: string]: string } = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}
