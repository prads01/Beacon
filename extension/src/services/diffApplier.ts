/**
 * Service for applying code diffs to the editor
 * Handles parsing unified diff format and applying changes
 */

import * as vscode from 'vscode';
import * as diff from 'diff';
import { logger } from '../utils/logger';
import { getActiveEditor } from '../utils/helpers';

/**
 * Diff applier service
 */
export class DiffApplier {
  /**
   * Apply a unified diff to the active editor
   */
  public static async applyDiff(diffText: string): Promise<boolean> {
    const editor = getActiveEditor();
    if (!editor) {
      logger.error('No active editor to apply diff');
      return false;
    }

    try {
      const edits = this.parseDiffToEdits(diffText, editor.document);
      if (edits.length === 0) {
        logger.warn('No edits found in diff');
        return false;
      }

      const success = await editor.edit(editBuilder => {
        for (const edit of edits) {
          if (edit.type === 'delete') {
            editBuilder.delete(edit.range);
          } else if (edit.type === 'insert') {
            editBuilder.insert(edit.position, edit.text);
          } else if (edit.type === 'replace') {
            editBuilder.replace(edit.range, edit.text);
          }
        }
      });

      if (success) {
        logger.info('Diff applied successfully', { editsCount: edits.length });
      } else {
        logger.error('Failed to apply diff');
      }

      return success;
    } catch (error) {
      logger.error('Error applying diff', error);
      return false;
    }
  }

  /**
   * Apply refactored code by replacing a range
   */
  public static async applyRefactor(
    startLine: number,
    endLine: number,
    newCode: string
  ): Promise<boolean> {
    const editor = getActiveEditor();
    if (!editor) {
      logger.error('No active editor to apply refactor');
      return false;
    }

    try {
      const range = new vscode.Range(
        new vscode.Position(startLine, 0),
        new vscode.Position(endLine, editor.document.lineAt(endLine).text.length)
      );

      const success = await editor.edit(editBuilder => {
        editBuilder.replace(range, newCode);
      });

      if (success) {
        logger.info('Refactor applied successfully', { startLine, endLine });

        // Format the document after applying refactor
        await vscode.commands.executeCommand('editor.action.formatDocument');
      } else {
        logger.error('Failed to apply refactor');
      }

      return success;
    } catch (error) {
      logger.error('Error applying refactor', error);
      return false;
    }
  }

  /**
   * Replace entire document content
   */
  public static async replaceContent(newContent: string): Promise<boolean> {
    const editor = getActiveEditor();
    if (!editor) {
      return false;
    }

    try {
      const document = editor.document;
      const fullRange = new vscode.Range(
        document.positionAt(0),
        document.positionAt(document.getText().length)
      );

      const success = await editor.edit(editBuilder => {
        editBuilder.replace(fullRange, newContent);
      });

      if (success) {
        logger.info('Content replaced successfully');
      }

      return success;
    } catch (error) {
      logger.error('Error replacing content', error);
      return false;
    }
  }

  /**
   * Parse unified diff format into VSCode text edits
   */
  private static parseDiffToEdits(
    diffText: string,
    document: vscode.TextDocument
  ): Array<{
    type: 'insert' | 'delete' | 'replace';
    range: vscode.Range;
    position: vscode.Position;
    text: string;
  }> {
    const edits: Array<{
      type: 'insert' | 'delete' | 'replace';
      range: vscode.Range;
      position: vscode.Position;
      text: string;
    }> = [];

    try {
      // Parse the diff
      const patches = diff.parsePatch(diffText);

      for (const patch of patches) {
        for (const hunk of patch.hunks) {
          let currentLine = hunk.oldStart - 1; // Convert to 0-indexed

          let deleteStart: number | null = null;
          let deleteEnd: number | null = null;
          let insertText = '';

          for (const line of hunk.lines) {
            const operation = line[0];
            const content = line.substring(1);

            if (operation === '-') {
              // Deletion
              if (deleteStart === null) {
                deleteStart = currentLine;
              }
              deleteEnd = currentLine;
              currentLine++;
            } else if (operation === '+') {
              // Insertion
              if (insertText) {
                insertText += '\n';
              }
              insertText += content;
            } else {
              // Context line - apply any pending changes
              if (deleteStart !== null || insertText) {
                this.addEdit(edits, document, deleteStart, deleteEnd, insertText);
                deleteStart = null;
                deleteEnd = null;
                insertText = '';
              }
              currentLine++;
            }
          }

          // Apply any remaining changes
          if (deleteStart !== null || insertText) {
            this.addEdit(edits, document, deleteStart, deleteEnd, insertText);
          }
        }
      }
    } catch (error) {
      logger.error('Error parsing diff', error);
    }

    return edits;
  }

  /**
   * Add an edit operation
   */
  private static addEdit(
    edits: Array<{
      type: 'insert' | 'delete' | 'replace';
      range: vscode.Range;
      position: vscode.Position;
      text: string;
    }>,
    document: vscode.TextDocument,
    deleteStart: number | null,
    deleteEnd: number | null,
    insertText: string
  ): void {
    if (deleteStart !== null && deleteEnd !== null && insertText) {
      // Replace operation
      const range = new vscode.Range(
        new vscode.Position(deleteStart, 0),
        new vscode.Position(deleteEnd, document.lineAt(deleteEnd).text.length)
      );
      edits.push({
        type: 'replace',
        range,
        position: range.start,
        text: insertText
      });
    } else if (deleteStart !== null && deleteEnd !== null) {
      // Delete operation
      const range = new vscode.Range(
        new vscode.Position(deleteStart, 0),
        new vscode.Position(deleteEnd + 1, 0) // Include newline
      );
      edits.push({
        type: 'delete',
        range,
        position: range.start,
        text: ''
      });
    } else if (insertText) {
      // Insert operation
      const position = new vscode.Position(deleteStart || 0, 0);
      edits.push({
        type: 'insert',
        range: new vscode.Range(position, position),
        position,
        text: insertText + '\n'
      });
    }
  }

  /**
   * Preview diff before applying
   */
  public static async previewDiff(originalCode: string, refactoredCode: string): Promise<void> {
    const diffText = diff.createPatch(
      'code',
      originalCode,
      refactoredCode,
      'Original',
      'Refactored'
    );

    const document = await vscode.workspace.openTextDocument({
      content: diffText,
      language: 'diff'
    });

    await vscode.window.showTextDocument(document, {
      preview: true,
      viewColumn: vscode.ViewColumn.Beside
    });
  }

  /**
   * Create a unified diff from two code versions
   */
  public static createDiff(original: string, modified: string): string {
    return diff.createPatch('code', original, modified, 'Original', 'Modified');
  }

  /**
   * Get human-readable diff summary
   */
  public static getDiffSummary(diffText: string): {
    additions: number;
    deletions: number;
    changes: number;
  } {
    const patches = diff.parsePatch(diffText);
    let additions = 0;
    let deletions = 0;

    for (const patch of patches) {
      for (const hunk of patch.hunks) {
        for (const line of hunk.lines) {
          if (line[0] === '+') {
            additions++;
          } else if (line[0] === '-') {
            deletions++;
          }
        }
      }
    }

    return {
      additions,
      deletions,
      changes: Math.min(additions, deletions)
    };
  }

  /**
   * Validate that a diff can be applied
   */
  public static validateDiff(diffText: string, document: vscode.TextDocument): boolean {
    try {
      const patches = diff.parsePatch(diffText);

      for (const patch of patches) {
        for (const hunk of patch.hunks) {
          const startLine = hunk.oldStart - 1;

          // Check if line numbers are valid
          if (startLine < 0 || startLine >= document.lineCount) {
            logger.warn('Diff references invalid line numbers', { startLine });
            return false;
          }

          // Verify context lines match
          let currentLine = startLine;
          for (const line of hunk.lines) {
            if (line[0] === ' ' || line[0] === '-') {
              if (currentLine >= document.lineCount) {
                return false;
              }
              currentLine++;
            }
          }
        }
      }

      return true;
    } catch (error) {
      logger.error('Error validating diff', error);
      return false;
    }
  }
}
