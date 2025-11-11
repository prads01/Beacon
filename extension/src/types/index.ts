/**
 * Type definitions for Beacon VSCode Extension
 */

/**
 * Represents the code context sent to the backend API
 */
export interface CodeContext {
  /** The current file path */
  filePath: string;
  /** Programming language of the file */
  language: string;
  /** Full content of the file */
  content: string;
  /** Current cursor position */
  cursorPosition: Position;
  /** Selected text, if any */
  selection?: string;
  /** Code context around the cursor */
  surroundingContext: SurroundingContext;
  /** Additional metadata */
  metadata?: {
    projectRoot?: string;
    gitBranch?: string;
    dependencies?: string[];
  };
}

/**
 * Cursor position in the editor
 */
export interface Position {
  /** Line number (0-indexed) */
  line: number;
  /** Character position in the line (0-indexed) */
  character: number;
}

/**
 * Code context surrounding the cursor
 */
export interface SurroundingContext {
  /** Lines before the cursor */
  before: string;
  /** Lines after the cursor */
  after: string;
  /** Current line */
  currentLine: string;
  /** Function or class context, if detected */
  scope?: string;
}

/**
 * Analysis result from the backend
 */
export interface AnalysisResult {
  /** Whether the analysis was successful */
  success: boolean;
  /** Analysis findings */
  findings: Finding[];
  /** Overall code quality score (0-100) */
  qualityScore?: number;
  /** Suggestions for improvement */
  suggestions: Suggestion[];
  /** Timestamp of analysis */
  timestamp: string;
  /** Error message if analysis failed */
  error?: string;
}

/**
 * Individual finding from code analysis
 */
export interface Finding {
  /** Type of finding */
  type: 'error' | 'warning' | 'info' | 'suggestion';
  /** Finding severity */
  severity: 'critical' | 'high' | 'medium' | 'low';
  /** Description of the finding */
  message: string;
  /** Location in the code */
  location?: {
    line: number;
    column: number;
    endLine?: number;
    endColumn?: number;
  };
  /** Category of the finding */
  category?: string;
}

/**
 * Suggestion for code improvement
 */
export interface Suggestion {
  /** Unique identifier for the suggestion */
  id: string;
  /** Title of the suggestion */
  title: string;
  /** Detailed description */
  description: string;
  /** Type of suggestion */
  type: 'refactor' | 'performance' | 'style' | 'security' | 'best-practice';
  /** Priority level */
  priority: 'high' | 'medium' | 'low';
  /** Code diff if applicable */
  diff?: string;
  /** Estimated impact */
  impact?: string;
}

/**
 * Refactoring suggestion from the backend
 */
export interface RefactorSuggestion {
  /** Unique identifier */
  id: string;
  /** Type of refactoring */
  type: 'extract-method' | 'rename' | 'simplify' | 'optimize' | 'modernize';
  /** Title of the refactoring */
  title: string;
  /** Detailed explanation */
  explanation: string;
  /** Original code */
  originalCode: string;
  /** Refactored code */
  refactoredCode: string;
  /** Unified diff format */
  diff: string;
  /** Confidence score (0-1) */
  confidence: number;
  /** Expected benefits */
  benefits: string[];
  /** Potential risks */
  risks?: string[];
  /** Location to apply the refactoring */
  location: {
    startLine: number;
    endLine: number;
    startColumn?: number;
    endColumn?: number;
  };
}

/**
 * Benchmark result from the backend
 */
export interface BenchmarkResult {
  /** Whether benchmarking was successful */
  success: boolean;
  /** Benchmark metrics */
  metrics: {
    /** Execution time in milliseconds */
    executionTime?: number;
    /** Memory usage in bytes */
    memoryUsage?: number;
    /** CPU usage percentage */
    cpuUsage?: number;
    /** Custom metrics */
    custom?: Record<string, number>;
  };
  /** Comparison with best practices */
  comparison?: {
    /** Performance rating (0-100) */
    rating: number;
    /** Comparison message */
    message: string;
    /** Suggestions for improvement */
    suggestions: string[];
  };
  /** Timestamp of benchmark */
  timestamp: string;
  /** Error message if benchmarking failed */
  error?: string;
}

/**
 * API request payload for analysis
 */
export interface AnalyzeRequest {
  code: string;
  language: string;
  context: CodeContext;
  options?: {
    depth?: 'quick' | 'standard' | 'deep';
    focus?: string[];
  };
}

/**
 * API request payload for refactoring
 */
export interface RefactorRequest {
  code: string;
  language: string;
  context: CodeContext;
  type?: string;
  options?: {
    preserveComments?: boolean;
    modernize?: boolean;
    optimize?: boolean;
  };
}

/**
 * API request payload for benchmarking
 */
export interface BenchmarkRequest {
  code: string;
  language: string;
  context: CodeContext;
  options?: {
    iterations?: number;
    warmup?: number;
  };
}

/**
 * Generic API response wrapper
 */
export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: {
    message: string;
    code?: string;
    details?: unknown;
  };
  timestamp: string;
}

/**
 * Extension configuration
 */
export interface ExtensionConfig {
  apiEndpoint: string;
  idleDetectionEnabled: boolean;
  idleThresholdSeconds: number;
  contextLines: number;
  autoAnalyze: boolean;
  showNotifications: boolean;
  enableLogging: boolean;
  maxContextSize: number;
}

/**
 * Idle detection state
 */
export interface IdleState {
  isIdle: boolean;
  lastActivityTime: number;
  lastEditTime: number;
  currentFile?: string;
  currentPosition?: Position;
}

/**
 * Dashboard data
 */
export interface DashboardData {
  totalAnalyses: number;
  totalRefactorings: number;
  totalBenchmarks: number;
  averageQualityScore: number;
  recentActivity: ActivityItem[];
  topIssues: Finding[];
}

/**
 * Activity item for dashboard
 */
export interface ActivityItem {
  type: 'analysis' | 'refactor' | 'benchmark';
  timestamp: string;
  file: string;
  result: string;
}

/**
 * Webview message types
 */
export interface WebviewMessage {
  command: string;
  data?: unknown;
}

/**
 * Suggestion panel message
 */
export interface SuggestionPanelMessage extends WebviewMessage {
  command: 'applySuggestion' | 'dismissSuggestion' | 'showDetails' | 'refresh';
  data?: {
    suggestionId?: string;
    [key: string]: unknown;
  };
}
