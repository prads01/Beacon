"""
Claude API service for AI-powered code analysis and refactoring.

This module handles all interactions with the Anthropic Claude API,
including prompt engineering and response parsing.
"""

import os
from typing import List, Dict, Any, Optional
from anthropic import Anthropic, AsyncAnthropic
from app.models.schemas import (
    CodeContext,
    ComplexityMetrics,
    Issue,
    RefactoringGoalEnum
)
from app.utils.logger import get_logger

logger = get_logger(__name__)


class ClaudeService:
    """
    Service for interacting with Claude API.

    Handles code analysis, refactoring, and suggestion generation
    using Claude's advanced reasoning capabilities.
    """

    def __init__(self):
        """Initialize Claude API client."""
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable is required")

        self.client = AsyncAnthropic(api_key=api_key)
        self.model = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-5-20250929")
        self.max_tokens = int(os.getenv("CLAUDE_MAX_TOKENS", "4096"))
        self.temperature = float(os.getenv("CLAUDE_TEMPERATURE", "0.7"))

        logger.info(f"Claude service initialized with model: {self.model}")

    async def generate_text(
        self,
        prompt: str,
        *,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        system_prompt: Optional[str] = None
    ) -> str:
        """
        Generate free-form text using Claude.

        Args:
            prompt: User-facing instruction/content.
            max_tokens: Optional override for token budget.
            temperature: Optional override for sampling temperature.
            system_prompt: Optional system message to prime behavior.

        Returns:
            Claude's textual response.
        """
        if not prompt or not prompt.strip():
            raise ValueError("Prompt must be a non-empty string")

        try:
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens or self.max_tokens,
                temperature=self.temperature if temperature is None else temperature,
                system=system_prompt,
                messages=[{
                    "role": "user",
                    "content": prompt.strip()
                }]
            )

            # Concatenate all text blocks to support multi-block responses.
            parts = []
            for block in response.content or []:
                text = getattr(block, "text", None)
                if text:
                    parts.append(text)
            return "\n".join(parts).strip()

        except Exception as e:
            logger.error(f"Error generating text with Claude: {e}")
            raise

    async def get_analysis_suggestions(
        self,
        code: str,
        complexity: ComplexityMetrics,
        issues: List[Issue],
        context: Optional[CodeContext] = None
    ) -> List[str]:
        """
        Get AI-powered improvement suggestions for code.

        Args:
            code: Source code to analyze
            complexity: Complexity metrics
            issues: Detected code issues
            context: Optional code context

        Returns:
            List of improvement suggestions
        """
        try:
            # Build context information
            context_str = self._build_context_string(context)

            # Build issues summary
            issues_str = "\n".join([
                f"- [{issue.severity}] Line {issue.line_number}: {issue.message}"
                for issue in issues[:10]  # Limit to top 10 issues
            ])

            prompt = f"""You are an expert code reviewer. Analyze the following code and provide actionable improvement suggestions.

Code Context:
{context_str}

Complexity Metrics:
- Cyclomatic Complexity: {complexity.cyclomatic_complexity}
- Cognitive Complexity: {complexity.cognitive_complexity}
- Lines of Code: {complexity.lines_of_code}
- Maintainability Index: {complexity.maintainability_index}

Detected Issues:
{issues_str or "No major issues detected"}

Code to Analyze:
```
{code}
```

Please provide 3-5 specific, actionable suggestions to improve this code. Focus on:
1. Reducing complexity
2. Improving readability
3. Following best practices
4. Addressing the detected issues

Format each suggestion as a concise, actionable statement."""

            response = await self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            # Parse suggestions from response
            suggestions_text = response.content[0].text
            suggestions = self._parse_suggestions(suggestions_text)

            return suggestions

        except Exception as e:
            logger.error(f"Error getting analysis suggestions: {e}")
            raise

    async def refactor_code(
        self,
        code: str,
        goal: RefactoringGoalEnum,
        context: Optional[CodeContext] = None,
        relevant_patterns: List[Dict[str, Any]] = None,
        preserve_functionality: bool = True,
        apply_best_practices: bool = True
    ) -> Dict[str, Any]:
        """
        Refactor code using Claude AI.

        Args:
            code: Original source code
            goal: Refactoring goal
            context: Optional code context
            relevant_patterns: Relevant code patterns from RAG
            preserve_functionality: Whether to preserve exact functionality
            apply_best_practices: Apply language-specific best practices

        Returns:
            Dictionary with refactored code, changes, and explanation
        """
        try:
            context_str = self._build_context_string(context)
            patterns_str = self._build_patterns_string(relevant_patterns)

            goal_descriptions = {
                RefactoringGoalEnum.PERFORMANCE: "optimize for performance and efficiency",
                RefactoringGoalEnum.READABILITY: "improve code readability and clarity",
                RefactoringGoalEnum.MAINTAINABILITY: "enhance maintainability and modularity",
                RefactoringGoalEnum.SECURITY: "strengthen security and fix vulnerabilities",
                RefactoringGoalEnum.BEST_PRACTICES: "apply industry best practices and patterns"
            }

            goal_desc = goal_descriptions.get(goal, "improve overall code quality")

            prompt = f"""You are an expert software engineer. Refactor the following code to {goal_desc}.

Code Context:
{context_str}

{"Relevant Patterns and Best Practices:" if patterns_str else ""}
{patterns_str}

Refactoring Requirements:
- Goal: {goal.value}
- Preserve Functionality: {preserve_functionality}
- Apply Best Practices: {apply_best_practices}

Original Code:
```
{code}
```

Please provide:
1. The refactored code
2. A list of specific changes made
3. A detailed explanation of why these changes improve the code

Format your response as follows:
REFACTORED_CODE:
```
[refactored code here]
```

CHANGES_MADE:
- [change 1]
- [change 2]
- [change 3]

EXPLANATION:
[detailed explanation]

CONFIDENCE: [0.0-1.0 score indicating confidence in this refactoring]"""

            response = await self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            # Parse response
            response_text = response.content[0].text
            result = self._parse_refactoring_response(response_text, code)

            return result

        except Exception as e:
            logger.error(f"Error refactoring code: {e}")
            raise

    async def preview_refactoring(
        self,
        code: str,
        goal: RefactoringGoalEnum,
        context: Optional[CodeContext] = None
    ) -> Dict[str, Any]:
        """
        Generate a quick preview of potential refactoring changes.

        Args:
            code: Source code
            goal: Refactoring goal
            context: Optional code context

        Returns:
            Dictionary with preview information
        """
        try:
            context_str = self._build_context_string(context)

            prompt = f"""Briefly analyze this code and suggest 3-5 specific changes to {goal.value}.

Code Context:
{context_str}

Code:
```
{code}
```

Provide a concise list of suggested changes."""

            response = await self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                temperature=self.temperature,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            suggestions_text = response.content[0].text
            suggestions = self._parse_suggestions(suggestions_text)

            return {
                "suggested_changes": suggestions,
                "goal": goal.value
            }

        except Exception as e:
            logger.error(f"Error generating preview: {e}")
            raise

    def _build_context_string(self, context: Optional[CodeContext]) -> str:
        """Build context string from CodeContext object."""
        if not context:
            return "No additional context provided"

        parts = [f"Language: {context.language.value}"]

        if context.file_path:
            parts.append(f"File: {context.file_path}")

        if context.framework:
            parts.append(f"Framework: {context.framework}")

        if context.dependencies:
            parts.append(f"Dependencies: {', '.join(context.dependencies)}")

        return "\n".join(parts)

    def _build_patterns_string(self, patterns: Optional[List[Dict[str, Any]]]) -> str:
        """Build patterns string from RAG results."""
        if not patterns:
            return ""

        pattern_strs = []
        for i, pattern in enumerate(patterns[:3], 1):  # Limit to top 3
            pattern_strs.append(f"{i}. {pattern.get('content', '')}")

        return "\n".join(pattern_strs)

    def _parse_suggestions(self, text: str) -> List[str]:
        """Parse suggestions from Claude response."""
        suggestions = []
        lines = text.strip().split('\n')

        for line in lines:
            line = line.strip()
            # Look for numbered or bulleted items
            if line and (line[0].isdigit() or line.startswith('-') or line.startswith('•')):
                # Clean up the line
                cleaned = line.lstrip('0123456789.-•) ').strip()
                if cleaned:
                    suggestions.append(cleaned)

        # If no structured suggestions found, split by newlines
        if not suggestions:
            suggestions = [s.strip() for s in lines if s.strip()]

        return suggestions[:10]  # Limit to 10 suggestions

    def _parse_refactoring_response(self, text: str, original_code: str) -> Dict[str, Any]:
        """Parse refactoring response from Claude."""
        result = {
            "refactored_code": original_code,
            "changes_made": [],
            "explanation": "",
            "confidence_score": 0.8
        }

        try:
            # Extract refactored code
            if "REFACTORED_CODE:" in text:
                code_section = text.split("REFACTORED_CODE:")[1].split("CHANGES_MADE:")[0]
                # Extract code from markdown code block
                if "```" in code_section:
                    code_parts = code_section.split("```")
                    if len(code_parts) >= 2:
                        # Remove language identifier if present
                        code = code_parts[1].strip()
                        if code.startswith(('python', 'javascript', 'typescript', 'java')):
                            code = '\n'.join(code.split('\n')[1:])
                        result["refactored_code"] = code.strip()

            # Extract changes
            if "CHANGES_MADE:" in text:
                changes_section = text.split("CHANGES_MADE:")[1].split("EXPLANATION:")[0]
                changes = self._parse_suggestions(changes_section)
                result["changes_made"] = changes

            # Extract explanation
            if "EXPLANATION:" in text:
                explanation_section = text.split("EXPLANATION:")[1]
                if "CONFIDENCE:" in explanation_section:
                    explanation_section = explanation_section.split("CONFIDENCE:")[0]
                result["explanation"] = explanation_section.strip()

            # Extract confidence score
            if "CONFIDENCE:" in text:
                confidence_section = text.split("CONFIDENCE:")[1].strip()
                try:
                    score = float(confidence_section.split()[0])
                    result["confidence_score"] = max(0.0, min(1.0, score))
                except:
                    pass

        except Exception as e:
            logger.warning(f"Error parsing refactoring response: {e}")

        return result
