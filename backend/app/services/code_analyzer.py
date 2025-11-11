"""
Code analysis service for static analysis and complexity metrics.

This module provides functionality for analyzing code complexity,
detecting issues, and calculating quality metrics.
"""

import ast
import re
from typing import List, Dict, Any
from radon.complexity import cc_visit
from radon.metrics import mi_visit, h_visit
from radon.raw import analyze

from app.models.schemas import ComplexityMetrics, Issue
from app.utils.logger import get_logger

logger = get_logger(__name__)


class CodeAnalyzer:
    """
    Service for static code analysis and complexity calculation.

    Provides methods for analyzing code structure, detecting issues,
    and calculating various complexity metrics.
    """

    def __init__(self):
        """Initialize code analyzer."""
        logger.info("Code analyzer initialized")

    def calculate_complexity(self, code: str, language: str = "python") -> ComplexityMetrics:
        """
        Calculate complexity metrics for code.

        Args:
            code: Source code to analyze
            language: Programming language

        Returns:
            ComplexityMetrics with calculated values
        """
        try:
            if language.lower() == "python":
                return self._calculate_python_complexity(code)
            else:
                # For other languages, use basic metrics
                return self._calculate_basic_complexity(code)

        except Exception as e:
            logger.error(f"Error calculating complexity: {e}")
            # Return default metrics on error
            return ComplexityMetrics(
                cyclomatic_complexity=1.0,
                cognitive_complexity=1.0,
                lines_of_code=len(code.split('\n')),
                maintainability_index=50.0
            )

    def _calculate_python_complexity(self, code: str) -> ComplexityMetrics:
        """Calculate complexity metrics for Python code."""
        try:
            # Calculate cyclomatic complexity
            cc_results = cc_visit(code)
            avg_complexity = sum(c.complexity for c in cc_results) / len(cc_results) if cc_results else 1.0

            # Calculate maintainability index
            mi_score = mi_visit(code, multi=True)
            mi_value = mi_score if isinstance(mi_score, (int, float)) else 50.0

            # Calculate Halstead metrics for cognitive complexity estimation
            halstead = h_visit(code)
            cognitive_complexity = halstead.total.difficulty if halstead.total else avg_complexity

            # Get raw metrics
            raw_metrics = analyze(code)
            loc = raw_metrics.loc

            return ComplexityMetrics(
                cyclomatic_complexity=round(avg_complexity, 2),
                cognitive_complexity=round(cognitive_complexity, 2),
                lines_of_code=loc,
                maintainability_index=round(max(0, min(100, mi_value)), 2)
            )

        except Exception as e:
            logger.warning(f"Error in Python complexity calculation: {e}")
            return self._calculate_basic_complexity(code)

    def _calculate_basic_complexity(self, code: str) -> ComplexityMetrics:
        """Calculate basic complexity metrics for any language."""
        lines = code.split('\n')
        loc = len([l for l in lines if l.strip() and not l.strip().startswith(('#', '//'))])

        # Count control flow statements as approximation
        control_keywords = ['if', 'else', 'elif', 'for', 'while', 'switch', 'case', 'catch', 'try']
        complexity_count = sum(1 for line in lines for keyword in control_keywords if keyword in line.lower())

        cyclomatic = max(1, complexity_count)
        cognitive = cyclomatic * 1.2  # Rough estimation

        # Estimate maintainability based on LOC and complexity
        if loc > 0:
            mi = max(0, min(100, 100 - (cyclomatic * 2) - (loc / 10)))
        else:
            mi = 50.0

        return ComplexityMetrics(
            cyclomatic_complexity=round(cyclomatic, 2),
            cognitive_complexity=round(cognitive, 2),
            lines_of_code=loc,
            maintainability_index=round(mi, 2)
        )

    def detect_issues(self, code: str, language: str = "python") -> List[Issue]:
        """
        Detect code issues and smells.

        Args:
            code: Source code to analyze
            language: Programming language

        Returns:
            List of detected issues
        """
        issues = []

        try:
            if language.lower() == "python":
                issues.extend(self._detect_python_issues(code))

            # General issues applicable to most languages
            issues.extend(self._detect_general_issues(code))

        except Exception as e:
            logger.error(f"Error detecting issues: {e}")

        return issues

    def _detect_python_issues(self, code: str) -> List[Issue]:
        """Detect Python-specific issues."""
        issues = []

        try:
            # Parse AST for Python
            tree = ast.parse(code)

            # Check for long functions
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    # Count lines in function
                    if hasattr(node, 'end_lineno') and hasattr(node, 'lineno'):
                        func_length = node.end_lineno - node.lineno
                        if func_length > 50:
                            issues.append(Issue(
                                severity="warning",
                                message=f"Function '{node.name}' is too long ({func_length} lines)",
                                line_number=node.lineno,
                                suggestion="Consider breaking this function into smaller functions"
                            ))

                # Check for deeply nested blocks
                if isinstance(node, (ast.If, ast.For, ast.While)):
                    depth = self._calculate_nesting_depth(node)
                    if depth > 3:
                        issues.append(Issue(
                            severity="warning",
                            message=f"Deeply nested code block (depth: {depth})",
                            line_number=node.lineno if hasattr(node, 'lineno') else None,
                            suggestion="Consider extracting nested logic into separate functions"
                        ))

                # Check for bare except clauses
                if isinstance(node, ast.ExceptHandler):
                    if node.type is None:
                        issues.append(Issue(
                            severity="error",
                            message="Bare except clause catches all exceptions",
                            line_number=node.lineno if hasattr(node, 'lineno') else None,
                            suggestion="Catch specific exceptions instead of using bare except"
                        ))

        except SyntaxError as e:
            issues.append(Issue(
                severity="error",
                message=f"Syntax error: {str(e)}",
                line_number=e.lineno,
                suggestion="Fix syntax error before proceeding"
            ))
        except Exception as e:
            logger.warning(f"Error in Python issue detection: {e}")

        return issues

    def _detect_general_issues(self, code: str) -> List[Issue]:
        """Detect general code issues."""
        issues = []
        lines = code.split('\n')

        # Check for long lines
        for i, line in enumerate(lines, 1):
            if len(line) > 120:
                issues.append(Issue(
                    severity="info",
                    message=f"Line exceeds 120 characters ({len(line)} chars)",
                    line_number=i,
                    suggestion="Break long lines for better readability"
                ))

        # Check for TODO/FIXME comments
        for i, line in enumerate(lines, 1):
            if 'TODO' in line or 'FIXME' in line:
                issues.append(Issue(
                    severity="info",
                    message="Unresolved TODO/FIXME comment",
                    line_number=i,
                    suggestion="Address TODO/FIXME comments before production"
                ))

        # Check for hardcoded credentials (basic check)
        credential_patterns = [
            r'password\s*=\s*["\'][^"\']+["\']',
            r'api[_-]?key\s*=\s*["\'][^"\']+["\']',
            r'secret\s*=\s*["\'][^"\']+["\']',
            r'token\s*=\s*["\'][^"\']+["\']'
        ]

        for i, line in enumerate(lines, 1):
            for pattern in credential_patterns:
                if re.search(pattern, line.lower()):
                    issues.append(Issue(
                        severity="error",
                        message="Potential hardcoded credential detected",
                        line_number=i,
                        suggestion="Use environment variables for sensitive data"
                    ))
                    break

        return issues

    def _calculate_nesting_depth(self, node: ast.AST, depth: int = 0) -> int:
        """Calculate maximum nesting depth of AST node."""
        max_depth = depth

        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.If, ast.For, ast.While, ast.With)):
                child_depth = self._calculate_nesting_depth(child, depth + 1)
                max_depth = max(max_depth, child_depth)

        return max_depth

    def estimate_refactor_time(
        self,
        complexity_metrics: ComplexityMetrics,
        issue_count: int
    ) -> int:
        """
        Estimate time required to refactor code (in minutes).

        Args:
            complexity_metrics: Code complexity metrics
            issue_count: Number of detected issues

        Returns:
            Estimated time in minutes
        """
        # Base time on lines of code (1 minute per 20 LOC)
        base_time = complexity_metrics.lines_of_code / 20

        # Add time for complexity (1 minute per complexity point)
        complexity_time = complexity_metrics.cyclomatic_complexity

        # Add time for issues (2 minutes per issue)
        issue_time = issue_count * 2

        # Factor in maintainability (lower MI = more time)
        mi_factor = (100 - complexity_metrics.maintainability_index) / 20

        total_time = base_time + complexity_time + issue_time + mi_factor

        # Round to nearest 5 minutes, minimum 5
        return max(5, round(total_time / 5) * 5)
