/**
 * Logging utility for Beacon extension
 * Provides structured logging with different severity levels
 */

import * as vscode from 'vscode';

/**
 * Log levels
 */
export enum LogLevel {
  DEBUG = 0,
  INFO = 1,
  WARN = 2,
  ERROR = 3
}

/**
 * Logger class for extension-wide logging
 */
export class Logger {
  private static instance: Logger;
  private outputChannel: vscode.OutputChannel;
  private logLevel: LogLevel = LogLevel.INFO;
  private enableLogging: boolean = false;

  private constructor() {
    this.outputChannel = vscode.window.createOutputChannel('Beacon');
  }

  /**
   * Get the singleton instance of the logger
   */
  public static getInstance(): Logger {
    if (!Logger.instance) {
      Logger.instance = new Logger();
    }
    return Logger.instance;
  }

  /**
   * Initialize the logger with configuration
   */
  public initialize(enableLogging: boolean, logLevel: LogLevel = LogLevel.INFO): void {
    this.enableLogging = enableLogging;
    this.logLevel = logLevel;
    this.info('Beacon logger initialized', { enableLogging, logLevel });
  }

  /**
   * Set the log level
   */
  public setLogLevel(level: LogLevel): void {
    this.logLevel = level;
  }

  /**
   * Enable or disable logging
   */
  public setEnabled(enabled: boolean): void {
    this.enableLogging = enabled;
  }

  /**
   * Show the output channel
   */
  public show(): void {
    this.outputChannel.show();
  }

  /**
   * Clear the output channel
   */
  public clear(): void {
    this.outputChannel.clear();
  }

  /**
   * Log a debug message
   */
  public debug(message: string, data?: unknown): void {
    this.log(LogLevel.DEBUG, message, data);
  }

  /**
   * Log an info message
   */
  public info(message: string, data?: unknown): void {
    this.log(LogLevel.INFO, message, data);
  }

  /**
   * Log a warning message
   */
  public warn(message: string, data?: unknown): void {
    this.log(LogLevel.WARN, message, data);
  }

  /**
   * Log an error message
   */
  public error(message: string, error?: unknown): void {
    const errorData = error instanceof Error ? {
      name: error.name,
      message: error.message,
      stack: error.stack
    } : error;
    this.log(LogLevel.ERROR, message, errorData);
  }

  /**
   * Internal log method
   */
  private log(level: LogLevel, message: string, data?: unknown): void {
    if (!this.enableLogging || level < this.logLevel) {
      return;
    }

    const timestamp = new Date().toISOString();
    const levelStr = LogLevel[level].padEnd(5);
    let logMessage = `[${timestamp}] [${levelStr}] ${message}`;

    if (data !== undefined) {
      try {
        const dataStr = typeof data === 'string'
          ? data
          : JSON.stringify(data, null, 2);
        logMessage += `\n${dataStr}`;
      } catch (e) {
        logMessage += `\n[Unable to stringify data: ${e}]`;
      }
    }

    this.outputChannel.appendLine(logMessage);

    // Also log errors to console for development
    if (level === LogLevel.ERROR) {
      console.error(message, data);
    }
  }

  /**
   * Dispose of the logger resources
   */
  public dispose(): void {
    this.outputChannel.dispose();
  }
}

// Export singleton instance
export const logger = Logger.getInstance();
