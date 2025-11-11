/**
 * Service for managing status bar items
 */

import * as vscode from 'vscode';
import { logger } from '../utils/logger';

/**
 * Status bar states
 */
export enum StatusBarState {
  IDLE = 'idle',
  ANALYZING = 'analyzing',
  REFACTORING = 'refactoring',
  BENCHMARKING = 'benchmarking',
  SUCCESS = 'success',
  ERROR = 'error',
  WARNING = 'warning'
}

/**
 * Status bar manager
 */
export class StatusBarManager {
  private statusBarItem: vscode.StatusBarItem;
  private currentState: StatusBarState = StatusBarState.IDLE;
  private statusTimeout?: NodeJS.Timeout;

  constructor() {
    this.statusBarItem = vscode.window.createStatusBarItem(
      vscode.StatusBarAlignment.Right,
      100
    );
    this.statusBarItem.command = 'beacon.showDashboard';
    this.setIdle();
    this.statusBarItem.show();
  }

  /**
   * Set status to idle
   */
  public setIdle(): void {
    this.currentState = StatusBarState.IDLE;
    this.statusBarItem.text = '$(beacon) Beacon';
    this.statusBarItem.tooltip = 'Beacon Code Assistant - Click to open dashboard';
    this.statusBarItem.backgroundColor = undefined;
    this.clearTimeout();
    logger.debug('Status bar: Idle');
  }

  /**
   * Set status to analyzing
   */
  public setAnalyzing(): void {
    this.currentState = StatusBarState.ANALYZING;
    this.statusBarItem.text = '$(sync~spin) Analyzing...';
    this.statusBarItem.tooltip = 'Beacon is analyzing your code';
    this.statusBarItem.backgroundColor = undefined;
    this.clearTimeout();
    logger.debug('Status bar: Analyzing');
  }

  /**
   * Set status to refactoring
   */
  public setRefactoring(): void {
    this.currentState = StatusBarState.REFACTORING;
    this.statusBarItem.text = '$(sync~spin) Refactoring...';
    this.statusBarItem.tooltip = 'Beacon is generating refactoring suggestions';
    this.statusBarItem.backgroundColor = undefined;
    this.clearTimeout();
    logger.debug('Status bar: Refactoring');
  }

  /**
   * Set status to benchmarking
   */
  public setBenchmarking(): void {
    this.currentState = StatusBarState.BENCHMARKING;
    this.statusBarItem.text = '$(sync~spin) Benchmarking...';
    this.statusBarItem.tooltip = 'Beacon is benchmarking your code';
    this.statusBarItem.backgroundColor = undefined;
    this.clearTimeout();
    logger.debug('Status bar: Benchmarking');
  }

  /**
   * Set status to success
   */
  public setSuccess(message: string, duration: number = 3000): void {
    this.currentState = StatusBarState.SUCCESS;
    this.statusBarItem.text = `$(check) ${message}`;
    this.statusBarItem.tooltip = message;
    this.statusBarItem.backgroundColor = undefined;
    logger.debug('Status bar: Success', { message });

    // Auto-revert to idle after duration
    this.setAutoRevert(duration);
  }

  /**
   * Set status to error
   */
  public setError(message: string, duration: number = 5000): void {
    this.currentState = StatusBarState.ERROR;
    this.statusBarItem.text = `$(error) ${message}`;
    this.statusBarItem.tooltip = `Error: ${message}`;
    this.statusBarItem.backgroundColor = new vscode.ThemeColor('statusBarItem.errorBackground');
    logger.debug('Status bar: Error', { message });

    // Auto-revert to idle after duration
    this.setAutoRevert(duration);
  }

  /**
   * Set status to warning
   */
  public setWarning(message: string, duration: number = 4000): void {
    this.currentState = StatusBarState.WARNING;
    this.statusBarItem.text = `$(warning) ${message}`;
    this.statusBarItem.tooltip = `Warning: ${message}`;
    this.statusBarItem.backgroundColor = new vscode.ThemeColor('statusBarItem.warningBackground');
    logger.debug('Status bar: Warning', { message });

    // Auto-revert to idle after duration
    this.setAutoRevert(duration);
  }

  /**
   * Set custom status
   */
  public setCustom(icon: string, text: string, tooltip?: string): void {
    this.statusBarItem.text = `$(${icon}) ${text}`;
    this.statusBarItem.tooltip = tooltip || text;
    this.statusBarItem.backgroundColor = undefined;
    this.clearTimeout();
    logger.debug('Status bar: Custom', { icon, text });
  }

  /**
   * Update status text without changing state
   */
  public updateText(text: string): void {
    const icon = this.getIconForState(this.currentState);
    this.statusBarItem.text = `$(${icon}) ${text}`;
  }

  /**
   * Update tooltip
   */
  public updateTooltip(tooltip: string): void {
    this.statusBarItem.tooltip = tooltip;
  }

  /**
   * Set progress indicator
   */
  public setProgress(percentage: number): void {
    const blocks = Math.floor(percentage / 10);
    const progressBar = '▓'.repeat(blocks) + '░'.repeat(10 - blocks);
    this.statusBarItem.text = `$(sync~spin) ${progressBar} ${percentage}%`;
    logger.debug('Status bar: Progress', { percentage });
  }

  /**
   * Show status bar item
   */
  public show(): void {
    this.statusBarItem.show();
  }

  /**
   * Hide status bar item
   */
  public hide(): void {
    this.statusBarItem.hide();
  }

  /**
   * Get current state
   */
  public getState(): StatusBarState {
    return this.currentState;
  }

  /**
   * Set auto-revert to idle
   */
  private setAutoRevert(duration: number): void {
    this.clearTimeout();
    this.statusTimeout = setTimeout(() => {
      this.setIdle();
    }, duration);
  }

  /**
   * Clear timeout
   */
  private clearTimeout(): void {
    if (this.statusTimeout) {
      clearTimeout(this.statusTimeout);
      this.statusTimeout = undefined;
    }
  }

  /**
   * Get icon for state
   */
  private getIconForState(state: StatusBarState): string {
    switch (state) {
      case StatusBarState.IDLE:
        return 'beacon';
      case StatusBarState.ANALYZING:
      case StatusBarState.REFACTORING:
      case StatusBarState.BENCHMARKING:
        return 'sync~spin';
      case StatusBarState.SUCCESS:
        return 'check';
      case StatusBarState.ERROR:
        return 'error';
      case StatusBarState.WARNING:
        return 'warning';
      default:
        return 'beacon';
    }
  }

  /**
   * Dispose of the status bar item
   */
  public dispose(): void {
    this.clearTimeout();
    this.statusBarItem.dispose();
    logger.debug('Status bar manager disposed');
  }
}
