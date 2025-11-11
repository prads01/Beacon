/**
 * Service for detecting user idle time
 * Tracks editor activity and triggers analysis when user appears stuck
 */

import * as vscode from 'vscode';
import { IdleState } from '../types';
import { ConfigManager } from '../utils/config';
import { logger } from '../utils/logger';
import { positionToObject, positionsEqual } from '../utils/helpers';

/**
 * Callback type for idle detection events
 */
export type IdleCallback = (state: IdleState) => void;

/**
 * Idle detector service
 */
export class IdleDetector {
  private enabled: boolean = true;
  private thresholdMs: number;
  private checkInterval: number = 1000; // Check every second
  private lastActivityTime: number = Date.now();
  private lastEditTime: number = Date.now();
  private lastPosition?: vscode.Position;
  private isCurrentlyIdle: boolean = false;
  private timer?: NodeJS.Timeout;
  private disposables: vscode.Disposable[] = [];
  private idleCallbacks: IdleCallback[] = [];

  constructor() {
    this.thresholdMs = ConfigManager.getIdleThreshold() * 1000;
    this.initialize();
  }

  /**
   * Initialize the idle detector
   */
  private initialize(): void {
    this.setupEventListeners();
    this.startMonitoring();
    logger.info('Idle detector initialized', {
      thresholdSeconds: this.thresholdMs / 1000
    });
  }

  /**
   * Setup event listeners for editor activity
   */
  private setupEventListeners(): void {
    // Text document change (typing)
    this.disposables.push(
      vscode.workspace.onDidChangeTextDocument(event => {
        if (event.document === vscode.window.activeTextEditor?.document) {
          this.recordActivity('edit');
          this.lastEditTime = Date.now();
        }
      })
    );

    // Cursor position change
    this.disposables.push(
      vscode.window.onDidChangeTextEditorSelection(event => {
        // Track editor activity
        event.textEditor;
        const newPosition = event.selections[0]?.active;

        if (newPosition && (!this.lastPosition || !positionsEqual(this.lastPosition, newPosition))) {
          this.recordActivity('cursor');
          this.lastPosition = newPosition;
        }
      })
    );

    // Active editor change
    this.disposables.push(
      vscode.window.onDidChangeActiveTextEditor(editor => {
        if (editor) {
          this.recordActivity('editor-change');
          this.lastPosition = editor.selection.active;
        }
      })
    );

    // Document save
    this.disposables.push(
      vscode.workspace.onDidSaveTextDocument(_document => {
        this.recordActivity('save');
      })
    );

    // Visible text editors change
    this.disposables.push(
      vscode.window.onDidChangeVisibleTextEditors(_editors => {
        this.recordActivity('visibility-change');
      })
    );
  }

  /**
   * Record user activity
   */
  private recordActivity(type: string): void {
    if (!this.enabled) {
      return;
    }

    const now = Date.now();
    this.lastActivityTime = now;

    logger.debug(`Activity recorded: ${type}`, {
      timeSinceLastActivity: now - this.lastActivityTime
    });

    // If we were idle, we're not anymore
    if (this.isCurrentlyIdle) {
      logger.info('User became active again');
      this.isCurrentlyIdle = false;
    }
  }

  /**
   * Start monitoring for idle state
   */
  private startMonitoring(): void {
    if (this.timer) {
      clearInterval(this.timer);
    }

    this.timer = setInterval(() => {
      this.checkIdleState();
    }, this.checkInterval);
  }

  /**
   * Check if user is currently idle
   */
  private checkIdleState(): void {
    if (!this.enabled) {
      return;
    }

    const now = Date.now();
    const timeSinceActivity = now - this.lastActivityTime;
    const timeSinceEdit = now - this.lastEditTime;

    // User is considered idle if they haven't had any activity for the threshold time
    const shouldBeIdle = timeSinceActivity >= this.thresholdMs;

    // Only trigger if transitioning from active to idle
    if (shouldBeIdle && !this.isCurrentlyIdle) {
      this.isCurrentlyIdle = true;
      this.onIdle(timeSinceEdit);
    }
  }

  /**
   * Called when idle state is detected
   */
  private onIdle(timeSinceEdit: number): void {
    const editor = vscode.window.activeTextEditor;
    if (!editor) {
      return;
    }

    const state: IdleState = {
      isIdle: true,
      lastActivityTime: this.lastActivityTime,
      lastEditTime: this.lastEditTime,
      currentFile: editor.document.uri.fsPath,
      currentPosition: positionToObject(editor.selection.active)
    };

    logger.info('User is idle', {
      timeSinceActivity: (Date.now() - this.lastActivityTime) / 1000,
      timeSinceEdit: timeSinceEdit / 1000,
      file: state.currentFile
    });

    // Notify all callbacks
    for (const callback of this.idleCallbacks) {
      try {
        callback(state);
      } catch (error) {
        logger.error('Error in idle callback', error);
      }
    }
  }

  /**
   * Register a callback for idle events
   */
  public onIdleDetected(callback: IdleCallback): vscode.Disposable {
    this.idleCallbacks.push(callback);

    return {
      dispose: () => {
        const index = this.idleCallbacks.indexOf(callback);
        if (index >= 0) {
          this.idleCallbacks.splice(index, 1);
        }
      }
    };
  }

  /**
   * Enable idle detection
   */
  public enable(): void {
    if (this.enabled) {
      return;
    }

    this.enabled = true;
    this.lastActivityTime = Date.now();
    this.lastEditTime = Date.now();
    this.isCurrentlyIdle = false;

    if (!this.timer) {
      this.startMonitoring();
    }

    logger.info('Idle detection enabled');
  }

  /**
   * Disable idle detection
   */
  public disable(): void {
    if (!this.enabled) {
      return;
    }

    this.enabled = false;
    this.isCurrentlyIdle = false;

    logger.info('Idle detection disabled');
  }

  /**
   * Check if idle detection is enabled
   */
  public isEnabled(): boolean {
    return this.enabled;
  }

  /**
   * Update the idle threshold
   */
  public setThreshold(seconds: number): void {
    this.thresholdMs = seconds * 1000;
    logger.info('Idle threshold updated', { seconds });
  }

  /**
   * Get current idle state
   */
  public getState(): IdleState {
    const editor = vscode.window.activeTextEditor;
    return {
      isIdle: this.isCurrentlyIdle,
      lastActivityTime: this.lastActivityTime,
      lastEditTime: this.lastEditTime,
      currentFile: editor?.document.uri.fsPath,
      currentPosition: editor ? positionToObject(editor.selection.active) : undefined
    };
  }

  /**
   * Get time since last activity in seconds
   */
  public getTimeSinceActivity(): number {
    return (Date.now() - this.lastActivityTime) / 1000;
  }

  /**
   * Get time since last edit in seconds
   */
  public getTimeSinceEdit(): number {
    return (Date.now() - this.lastEditTime) / 1000;
  }

  /**
   * Reset the idle timer
   */
  public reset(): void {
    this.lastActivityTime = Date.now();
    this.lastEditTime = Date.now();
    this.isCurrentlyIdle = false;
    logger.debug('Idle detector reset');
  }

  /**
   * Manually trigger idle detection (for testing)
   */
  public triggerIdle(): void {
    if (!this.isCurrentlyIdle) {
      this.isCurrentlyIdle = true;
      this.onIdle(Date.now() - this.lastEditTime);
    }
  }

  /**
   * Dispose of the idle detector
   */
  public dispose(): void {
    if (this.timer) {
      clearInterval(this.timer);
      this.timer = undefined;
    }

    for (const disposable of this.disposables) {
      disposable.dispose();
    }
    this.disposables = [];
    this.idleCallbacks = [];

    logger.info('Idle detector disposed');
  }
}
