/**
 * Configuration management for Beacon extension
 * Handles reading and updating extension settings
 */

import * as vscode from 'vscode';
import { ExtensionConfig } from '../types';
import { logger } from './logger';

/**
 * Configuration manager for the extension
 */
export class ConfigManager {
  private static readonly SECTION = 'beacon';

  /**
   * Get the complete extension configuration
   */
  public static getConfig(): ExtensionConfig {
    const config = vscode.workspace.getConfiguration(this.SECTION);

    return {
      apiEndpoint: config.get<string>('apiEndpoint', 'http://localhost:3001'),
      idleDetectionEnabled: config.get<boolean>('idleDetection.enabled', true),
      idleThresholdSeconds: config.get<number>('idleDetection.thresholdSeconds', 30),
      contextLines: config.get<number>('contextLines', 10),
      autoAnalyze: config.get<boolean>('autoAnalyze', true),
      showNotifications: config.get<boolean>('showNotifications', true),
      enableLogging: config.get<boolean>('enableLogging', false),
      maxContextSize: config.get<number>('maxContextSize', 5000)
    };
  }

  /**
   * Get a specific configuration value
   */
  public static get<T>(key: string, defaultValue: T): T {
    const config = vscode.workspace.getConfiguration(this.SECTION);
    return config.get<T>(key, defaultValue);
  }

  /**
   * Update a configuration value
   */
  public static async set(key: string, value: unknown, global: boolean = false): Promise<void> {
    try {
      const config = vscode.workspace.getConfiguration(this.SECTION);
      await config.update(key, value, global ? vscode.ConfigurationTarget.Global : vscode.ConfigurationTarget.Workspace);
      logger.info(`Configuration updated: ${key}`, { value });
    } catch (error) {
      logger.error(`Failed to update configuration: ${key}`, error);
      throw error;
    }
  }

  /**
   * Get the API endpoint URL
   */
  public static getApiEndpoint(): string {
    return this.get<string>('apiEndpoint', 'http://localhost:3001');
  }

  /**
   * Check if idle detection is enabled
   */
  public static isIdleDetectionEnabled(): boolean {
    return this.get<boolean>('idleDetection.enabled', true);
  }

  /**
   * Get the idle threshold in seconds
   */
  public static getIdleThreshold(): number {
    return this.get<number>('idleDetection.thresholdSeconds', 30);
  }

  /**
   * Get the number of context lines
   */
  public static getContextLines(): number {
    return this.get<number>('contextLines', 10);
  }

  /**
   * Check if auto-analyze is enabled
   */
  public static isAutoAnalyzeEnabled(): boolean {
    return this.get<boolean>('autoAnalyze', true);
  }

  /**
   * Check if notifications are enabled
   */
  public static areNotificationsEnabled(): boolean {
    return this.get<boolean>('showNotifications', true);
  }

  /**
   * Check if logging is enabled
   */
  public static isLoggingEnabled(): boolean {
    return this.get<boolean>('enableLogging', false);
  }

  /**
   * Get the maximum context size
   */
  public static getMaxContextSize(): number {
    return this.get<number>('maxContextSize', 5000);
  }

  /**
   * Watch for configuration changes
   */
  public static onConfigChange(callback: (config: ExtensionConfig) => void): vscode.Disposable {
    return vscode.workspace.onDidChangeConfiguration(event => {
      if (event.affectsConfiguration(this.SECTION)) {
        logger.debug('Configuration changed');
        callback(this.getConfig());
      }
    });
  }

  /**
   * Validate configuration
   */
  public static validate(): { valid: boolean; errors: string[] } {
    const errors: string[] = [];
    const config = this.getConfig();

    // Validate API endpoint
    if (!config.apiEndpoint) {
      errors.push('API endpoint is required');
    } else {
      try {
        new URL(config.apiEndpoint);
      } catch {
        errors.push('API endpoint must be a valid URL');
      }
    }

    // Validate idle threshold
    if (config.idleThresholdSeconds < 5) {
      errors.push('Idle threshold must be at least 5 seconds');
    }

    // Validate context lines
    if (config.contextLines < 0 || config.contextLines > 100) {
      errors.push('Context lines must be between 0 and 100');
    }

    // Validate max context size
    if (config.maxContextSize < 100) {
      errors.push('Max context size must be at least 100 characters');
    }

    return {
      valid: errors.length === 0,
      errors
    };
  }
}
