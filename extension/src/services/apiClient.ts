/**
 * HTTP client for communicating with Beacon backend API
 */

import axios, { AxiosInstance, AxiosError, AxiosRequestConfig } from 'axios';
import {
  ApiResponse,
  AnalyzeRequest,
  AnalysisResult,
  RefactorRequest,
  RefactorSuggestion,
  BenchmarkRequest,
  BenchmarkResult
} from '../types';
import { ConfigManager } from '../utils/config';
import { logger } from '../utils/logger';
import { ErrorHandler } from '../utils/errorHandler';

/**
 * API client for Beacon backend
 */
export class ApiClient {
  private client: AxiosInstance;
  private baseURL: string;

  constructor() {
    this.baseURL = ConfigManager.getApiEndpoint();
    this.client = this.createClient();
    this.setupInterceptors();
  }

  /**
   * Create axios instance with default configuration
   */
  private createClient(): AxiosInstance {
    return axios.create({
      baseURL: this.baseURL,
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
        'User-Agent': 'Beacon-VSCode-Extension/1.0.0'
      }
    });
  }

  /**
   * Setup request and response interceptors
   */
  private setupInterceptors(): void {
    // Request interceptor
    this.client.interceptors.request.use(
      config => {
        logger.debug(`API Request: ${config.method?.toUpperCase()} ${config.url}`, {
          data: config.data
        });
        return config;
      },
      error => {
        logger.error('API Request Error', error);
        return Promise.reject(error);
      }
    );

    // Response interceptor
    this.client.interceptors.response.use(
      response => {
        logger.debug(`API Response: ${response.status} ${response.config.url}`, {
          data: response.data
        });
        return response;
      },
      error => {
        this.handleError(error);
        return Promise.reject(error);
      }
    );
  }

  /**
   * Handle API errors
   */
  private handleError(error: AxiosError): void {
    if (error.response) {
      // Server responded with error status
      logger.error('API Error Response', {
        status: error.response.status,
        data: error.response.data,
        url: error.config?.url
      });
    } else if (error.request) {
      // Request was made but no response received
      logger.error('API No Response', {
        url: error.config?.url,
        message: 'No response received from server'
      });
    } else {
      // Error setting up the request
      logger.error('API Request Setup Error', error);
    }
  }

  /**
   * Update the base URL
   */
  public updateBaseURL(url: string): void {
    this.baseURL = url;
    this.client.defaults.baseURL = url;
    logger.info('API base URL updated', { url });
  }

  /**
   * Analyze code
   */
  public async analyzeCode(request: AnalyzeRequest): Promise<AnalysisResult> {
    try {
      const response = await this.client.post<ApiResponse<AnalysisResult>>(
        '/api/analyze',
        request
      );

      if (response.data.success && response.data.data) {
        return response.data.data;
      }

      throw ErrorHandler.apiError(
        response.data.error?.message || 'Analysis failed',
        response.data.error
      );
    } catch (error) {
      if (axios.isAxiosError(error)) {
        if (error.code === 'ECONNREFUSED') {
          throw ErrorHandler.networkError(
            'Cannot connect to Beacon API. Please ensure the backend is running.',
            { url: this.baseURL }
          );
        }
        if (error.response?.status === 404) {
          throw ErrorHandler.apiError(
            'API endpoint not found. Please check your configuration.',
            { url: error.config?.url }
          );
        }
      }
      throw error;
    }
  }

  /**
   * Refactor code
   */
  public async refactorCode(request: RefactorRequest): Promise<RefactorSuggestion[]> {
    try {
      const response = await this.client.post<ApiResponse<RefactorSuggestion[]>>(
        '/api/refactor',
        request
      );

      if (response.data.success && response.data.data) {
        return response.data.data;
      }

      throw ErrorHandler.apiError(
        response.data.error?.message || 'Refactoring failed',
        response.data.error
      );
    } catch (error) {
      if (axios.isAxiosError(error)) {
        if (error.code === 'ECONNREFUSED') {
          throw ErrorHandler.networkError(
            'Cannot connect to Beacon API. Please ensure the backend is running.',
            { url: this.baseURL }
          );
        }
      }
      throw error;
    }
  }

  /**
   * Benchmark code
   */
  public async benchmarkCode(request: BenchmarkRequest): Promise<BenchmarkResult> {
    try {
      const response = await this.client.post<ApiResponse<BenchmarkResult>>(
        '/api/benchmark',
        request
      );

      if (response.data.success && response.data.data) {
        return response.data.data;
      }

      throw ErrorHandler.apiError(
        response.data.error?.message || 'Benchmarking failed',
        response.data.error
      );
    } catch (error) {
      if (axios.isAxiosError(error)) {
        if (error.code === 'ECONNREFUSED') {
          throw ErrorHandler.networkError(
            'Cannot connect to Beacon API. Please ensure the backend is running.',
            { url: this.baseURL }
          );
        }
      }
      throw error;
    }
  }

  /**
   * Check API health
   */
  public async checkHealth(): Promise<boolean> {
    try {
      const response = await this.client.get('/api/health', {
        timeout: 5000
      });
      return response.status === 200;
    } catch (error) {
      logger.warn('API health check failed', error);
      return false;
    }
  }

  /**
   * Get API version
   */
  public async getVersion(): Promise<string | undefined> {
    try {
      const response = await this.client.get<{ version: string }>('/api/version');
      return response.data.version;
    } catch (error) {
      logger.warn('Failed to get API version', error);
      return undefined;
    }
  }

  /**
   * Make a generic GET request
   */
  public async get<T>(endpoint: string, config?: AxiosRequestConfig): Promise<T> {
    const response = await this.client.get<T>(endpoint, config);
    return response.data;
  }

  /**
   * Make a generic POST request
   */
  public async post<T>(endpoint: string, data?: unknown, config?: AxiosRequestConfig): Promise<T> {
    const response = await this.client.post<T>(endpoint, data, config);
    return response.data;
  }

  /**
   * Make a generic PUT request
   */
  public async put<T>(endpoint: string, data?: unknown, config?: AxiosRequestConfig): Promise<T> {
    const response = await this.client.put<T>(endpoint, data, config);
    return response.data;
  }

  /**
   * Make a generic DELETE request
   */
  public async delete<T>(endpoint: string, config?: AxiosRequestConfig): Promise<T> {
    const response = await this.client.delete<T>(endpoint, config);
    return response.data;
  }
}
