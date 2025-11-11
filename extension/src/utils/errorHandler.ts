/**
 * Centralized error handling for Beacon extension
 */

import * as vscode from 'vscode';
import { logger } from './logger';
import { ConfigManager } from './config';

/**
 * Custom error types
 */
export enum ErrorType {
  NETWORK = 'NETWORK',
  API = 'API',
  VALIDATION = 'VALIDATION',
  FILE_SYSTEM = 'FILE_SYSTEM',
  PARSE = 'PARSE',
  UNKNOWN = 'UNKNOWN'
}

/**
 * Custom error class for Beacon
 */
export class BeaconError extends Error {
  constructor(
    message: string,
    public type: ErrorType = ErrorType.UNKNOWN,
    public details?: unknown
  ) {
    super(message);
    this.name = 'BeaconError';
    Object.setPrototypeOf(this, BeaconError.prototype);
  }
}

/**
 * Error handler class
 */
export class ErrorHandler {
  /**
   * Handle an error with appropriate logging and user notification
   */
  public static handle(error: unknown, context?: string): void {
    const beaconError = this.normalizeError(error);
    const contextMsg = context ? `[${context}] ` : '';
    const fullMessage = `${contextMsg}${beaconError.message}`;

    // Log the error
    logger.error(fullMessage, {
      type: beaconError.type,
      details: beaconError.details,
      stack: beaconError.stack
    });

    // Show user notification if enabled
    if (ConfigManager.areNotificationsEnabled()) {
      this.showErrorNotification(beaconError, context);
    }
  }

  /**
   * Handle an error and rethrow it
   */
  public static handleAndThrow(error: unknown, context?: string): never {
    this.handle(error, context);
    throw error;
  }

  /**
   * Normalize any error to BeaconError
   */
  private static normalizeError(error: unknown): BeaconError {
    if (error instanceof BeaconError) {
      return error;
    }

    if (error instanceof Error) {
      // Detect error type from error properties
      const type = this.detectErrorType(error);
      return new BeaconError(error.message, type, error);
    }

    if (typeof error === 'string') {
      return new BeaconError(error);
    }

    return new BeaconError('An unknown error occurred', ErrorType.UNKNOWN, error);
  }

  /**
   * Detect error type from error object
   */
  private static detectErrorType(error: Error): ErrorType {
    const message = error.message.toLowerCase();

    if (message.includes('network') || message.includes('fetch') || message.includes('timeout')) {
      return ErrorType.NETWORK;
    }

    if (message.includes('api') || message.includes('response') || message.includes('status')) {
      return ErrorType.API;
    }

    if (message.includes('validation') || message.includes('invalid')) {
      return ErrorType.VALIDATION;
    }

    if (message.includes('file') || message.includes('enoent') || message.includes('permission')) {
      return ErrorType.FILE_SYSTEM;
    }

    if (message.includes('parse') || message.includes('json') || message.includes('syntax')) {
      return ErrorType.PARSE;
    }

    return ErrorType.UNKNOWN;
  }

  /**
   * Show error notification to user
   */
  private static showErrorNotification(error: BeaconError, context?: string): void {
    const contextMsg = context ? `${context}: ` : '';
    const message = `${contextMsg}${error.message}`;

    const actions = this.getErrorActions(error.type);

    vscode.window.showErrorMessage(message, ...actions).then(action => {
      if (action === 'Show Logs') {
        logger.show();
      } else if (action === 'Open Settings') {
        vscode.commands.executeCommand('workbench.action.openSettings', 'beacon');
      } else if (action === 'Retry') {
        // Retry action is handled by the caller
      }
    });
  }

  /**
   * Get appropriate actions based on error type
   */
  private static getErrorActions(type: ErrorType): string[] {
    const baseActions = ['Show Logs'];

    switch (type) {
      case ErrorType.NETWORK:
      case ErrorType.API:
        return [...baseActions, 'Open Settings', 'Retry'];
      case ErrorType.VALIDATION:
        return [...baseActions, 'Open Settings'];
      default:
        return baseActions;
    }
  }

  /**
   * Wrap an async function with error handling
   */
  public static async wrap<T>(
    fn: () => Promise<T>,
    context?: string
  ): Promise<T | undefined> {
    try {
      return await fn();
    } catch (error) {
      this.handle(error, context);
      return undefined;
    }
  }

  /**
   * Create a network error
   */
  public static networkError(message: string, details?: unknown): BeaconError {
    return new BeaconError(message, ErrorType.NETWORK, details);
  }

  /**
   * Create an API error
   */
  public static apiError(message: string, details?: unknown): BeaconError {
    return new BeaconError(message, ErrorType.API, details);
  }

  /**
   * Create a validation error
   */
  public static validationError(message: string, details?: unknown): BeaconError {
    return new BeaconError(message, ErrorType.VALIDATION, details);
  }

  /**
   * Create a file system error
   */
  public static fileSystemError(message: string, details?: unknown): BeaconError {
    return new BeaconError(message, ErrorType.FILE_SYSTEM, details);
  }

  /**
   * Create a parse error
   */
  public static parseError(message: string, details?: unknown): BeaconError {
    return new BeaconError(message, ErrorType.PARSE, details);
  }
}
