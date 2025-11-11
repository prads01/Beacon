/**
 * Beacon API Client
 *
 * Simple API client for Beacon backend.
 */

import axios, { AxiosInstance } from 'axios';
import * as vscode from 'vscode';

export interface CodeContext {
    language: string;
    file_path?: string;
    framework?: string;
    dependencies?: string[];
}

export interface ComplexityMetrics {
    cyclomatic_complexity: number;
    cognitive_complexity: number;
    lines_of_code: number;
    maintainability_index: number;
}

export interface Issue {
    severity: string;
    message: string;
    line_number?: number;
    suggestion?: string;
}

export interface AnalyzeResponse {
    complexity: ComplexityMetrics;
    issues: Issue[];
    suggestions: string[];
    security_concerns: Issue[];
    estimated_refactor_time: number;
}

export interface RefactorResponse {
    original_code: string;
    refactored_code: string;
    changes_made: string[];
    explanation: string;
    complexity_before: ComplexityMetrics;
    complexity_after: ComplexityMetrics;
    confidence_score: number;
    firebase_doc_id?: string;
}

export interface HistoryEntry {
    id: string;
    original_code: string;
    refactored_code: string;
    goal: string;
    changes_made: string[];
    explanation: string;
    scores: {
        confidence: number;
        complexity_improvement: number;
        maintainability_improvement: number;
    };
    metadata: {
        language: string;
        file_path?: string;
        timestamp: string;
    };
}

export interface HistoryStats {
    total_refactorings: number;
    average_confidence: number;
    languages: Record<string, number>;
    goals: Record<string, number>;
    enabled: boolean;
}

export class BeaconApiClient {
    private client: AxiosInstance;
    private outputChannel: vscode.OutputChannel;
    private logEnabled: boolean;

    constructor(baseURL: string, outputChannel: vscode.OutputChannel) {
        this.client = axios.create({
            baseURL,
            timeout: 60000,
            headers: {
                'Content-Type': 'application/json'
            }
        });
        this.outputChannel = outputChannel;
        this.logEnabled = vscode.workspace.getConfiguration('beacon').get<boolean>('enableLogging') === true;

        this.setupInterceptors();
    }

    private setupInterceptors() {
        this.client.interceptors.request.use(config => {
            if (this.logEnabled) {
                this.outputChannel.appendLine(`API Request: ${config.method?.toUpperCase()} ${config.url}`);
            }
            return config;
        });

        this.client.interceptors.response.use(
            response => {
                if (this.logEnabled) {
                    this.outputChannel.appendLine(`API Response: ${response.status}`);
                }
                return response;
            },
            error => {
                const msg = error.response?.data?.detail || error.message;
                if (this.logEnabled) {
                    this.outputChannel.appendLine(`API Error: ${msg}`);
                }
                return Promise.reject(error);
            }
        );
    }

    async checkHealth(): Promise<boolean> {
        try {
            const response = await this.client.get('/health');
            return response.status === 200;
        } catch {
            return false;
        }
    }

    async analyzeCode(code: string, context: CodeContext): Promise<AnalyzeResponse> {
        const response = await this.client.post('/api/analyze/', {
            code,
            context,
            include_suggestions: true
        });
        return response.data;
    }

    async refactorCode(
        code: string,
        goal: string,
        context: CodeContext
    ): Promise<RefactorResponse> {
        const response = await this.client.post('/api/refactor-v2/', {
            code,
            goal,
            context,
            preserve_functionality: true,
            apply_best_practices: true
        });
        return response.data;
    }

    async getHistory(limit: number = 50): Promise<HistoryEntry[]> {
        const response = await this.client.get('/api/history/', {
            params: { limit }
        });
        return response.data;
    }

    async getHistoryEntry(docId: string): Promise<HistoryEntry> {
        const response = await this.client.get(`/api/history/${docId}`);
        return response.data;
    }

    async getHistoryStats(): Promise<HistoryStats> {
        const response = await this.client.get('/api/history/stats/overview');
        return response.data;
    }

    async deleteHistoryEntry(docId: string): Promise<void> {
        await this.client.delete(`/api/history/${docId}`);
    }
}
