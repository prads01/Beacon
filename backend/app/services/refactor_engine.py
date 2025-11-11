"""
Refactoring engine for applying and validating code transformations.

This module provides functionality for validating refactored code
and ensuring it maintains the expected behavior.
"""

import ast
import difflib
from typing import Dict, Any, List
import re
import json
from typing import Tuple, Dict, Any

from app.utils.logger import get_logger

logger = get_logger(__name__)


class RefactorEngine:
    """
    Service for applying and validating code refactorings.

    Ensures that refactored code maintains functionality and
    meets quality standards.
    """

    def __init__(self):
        """Initialize refactor engine."""
        logger.info("Refactor engine initialized")

    def validate_refactoring(
        self,
        original_code: str,
        refactored_code: str,
        language: str = "python",
        preserve_functionality: bool = True
    ) -> Dict[str, Any]:
        """
        Validate refactored code against original.

        Args:
            original_code: Original source code
            refactored_code: Refactored source code
            language: Programming language
            preserve_functionality: Whether functionality must be preserved

        Returns:
            Dictionary with validation results
        """
        validation_result = {
            "is_valid": True,
            "errors": [],
            "warnings": [],
            "changes_summary": {}
        }

        try:
            # Check if code is identical (no changes made)
            if original_code.strip() == refactored_code.strip():
                validation_result["warnings"].append(
                    "Refactored code is identical to original"
                )

            # Language-specific validation
            if language.lower() == "python":
                python_validation = self._validate_python_refactoring(
                    original_code,
                    refactored_code,
                    preserve_functionality
                )
                validation_result.update(python_validation)
            else:
                # Basic validation for other languages
                basic_validation = self._validate_basic_refactoring(
                    original_code,
                    refactored_code
                )
                validation_result.update(basic_validation)

            # Calculate changes summary
            changes_summary = self._calculate_changes_summary(
                original_code,
                refactored_code
            )
            validation_result["changes_summary"] = changes_summary

            # Determine overall validity
            validation_result["is_valid"] = len(validation_result["errors"]) == 0

        except Exception as e:
            logger.error(f"Error validating refactoring: {e}")
            validation_result["is_valid"] = False
            validation_result["errors"].append(f"Validation error: {str(e)}")

        return validation_result

    def _validate_python_refactoring(
        self,
        original: str,
        refactored: str,
        preserve_functionality: bool
    ) -> Dict[str, Any]:
        """
        Validate Python code refactoring.

        Args:
            original: Original Python code
            refactored: Refactored Python code
            preserve_functionality: Whether to check functionality preservation

        Returns:
            Dictionary with validation details
        """
        result = {
            "errors": [],
            "warnings": []
        }

        try:
            # Parse both code versions
            original_ast = ast.parse(original)
            refactored_ast = ast.parse(refactored)

            # Extract function signatures
            original_funcs = self._extract_function_signatures(original_ast)
            refactored_funcs = self._extract_function_signatures(refactored_ast)

            if preserve_functionality:
                # Check if public API is preserved
                missing_funcs = set(original_funcs.keys()) - set(refactored_funcs.keys())
                if missing_funcs:
                    result["errors"].append(
                        f"Functions removed: {', '.join(missing_funcs)}"
                    )

                # Check for signature changes
                for func_name in original_funcs:
                    if func_name in refactored_funcs:
                        orig_sig = original_funcs[func_name]
                        new_sig = refactored_funcs[func_name]

                        if orig_sig != new_sig:
                            result["warnings"].append(
                                f"Function signature changed: {func_name}"
                            )

            # Extract class definitions
            original_classes = self._extract_class_names(original_ast)
            refactored_classes = self._extract_class_names(refactored_ast)

            if preserve_functionality:
                missing_classes = set(original_classes) - set(refactored_classes)
                if missing_classes:
                    result["errors"].append(
                        f"Classes removed: {', '.join(missing_classes)}"
                    )

        except SyntaxError as e:
            result["errors"].append(f"Syntax error in refactored code: {str(e)}")
        except Exception as e:
            logger.warning(f"Error in Python validation: {e}")
            result["warnings"].append(f"Could not fully validate: {str(e)}")

        return result

    def _validate_basic_refactoring(
        self,
        original: str,
        refactored: str
    ) -> Dict[str, Any]:
        """
        Perform basic validation for any language.

        Args:
            original: Original code
            refactored: Refactored code

        Returns:
            Dictionary with validation details
        """
        result = {
            "errors": [],
            "warnings": []
        }

        # Check for empty refactored code
        if not refactored.strip():
            result["errors"].append("Refactored code is empty")
            return result

        # Check for significant size reduction (might indicate lost code)
        original_lines = len(original.split('\n'))
        refactored_lines = len(refactored.split('\n'))

        if refactored_lines < original_lines * 0.3:
            result["warnings"].append(
                f"Refactored code is significantly shorter ({refactored_lines} vs {original_lines} lines)"
            )

        return result

    def _extract_function_signatures(self, tree: ast.AST) -> Dict[str, List[str]]:
        """
        Extract function signatures from AST.

        Args:
            tree: AST tree

        Returns:
            Dictionary mapping function names to parameter lists
        """
        functions = {}

        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                # Skip private functions (starting with _)
                if not node.name.startswith('_'):
                    params = [arg.arg for arg in node.args.args]
                    functions[node.name] = params

        return functions

    def _extract_class_names(self, tree: ast.AST) -> List[str]:
        """
        Extract class names from AST.

        Args:
            tree: AST tree

        Returns:
            List of class names
        """
        classes = []

        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                # Skip private classes (starting with _)
                if not node.name.startswith('_'):
                    classes.append(node.name)

        return classes

    def _calculate_changes_summary(
        self,
        original: str,
        refactored: str
    ) -> Dict[str, Any]:
        """
        Calculate summary of changes between original and refactored code.

        Args:
            original: Original code
            refactored: Refactored code

        Returns:
            Dictionary with changes summary
        """
        original_lines = original.split('\n')
        refactored_lines = refactored.split('\n')

        # Calculate diff
        diff = list(difflib.unified_diff(
            original_lines,
            refactored_lines,
            lineterm=''
        ))

        # Count additions and deletions
        additions = sum(1 for line in diff if line.startswith('+') and not line.startswith('+++'))
        deletions = sum(1 for line in diff if line.startswith('-') and not line.startswith('---'))

        # Calculate similarity ratio
        similarity = difflib.SequenceMatcher(
            None,
            original,
            refactored
        ).ratio()

        return {
            "lines_added": additions,
            "lines_deleted": deletions,
            "lines_changed": additions + deletions,
            "similarity_ratio": round(similarity, 3),
            "original_lines": len(original_lines),
            "refactored_lines": len(refactored_lines)
        }

    def apply_refactoring(
        self,
        code: str,
        transformations: List[Dict[str, Any]],
        language: str = "python"
    ) -> str:
        """
        Apply a series of refactoring transformations to code.

        This is a placeholder for future implementation of programmatic
        refactoring transformations.

        Args:
            code: Source code
            transformations: List of transformations to apply
            language: Programming language

        Returns:
            Refactored code
        """
        # TODO: Implement programmatic refactoring transformations
        # This would include operations like:
        # - Extract method
        # - Rename variable
        # - Inline variable
        # - Extract constant
        # - etc.

        logger.warning("Programmatic refactoring not yet implemented")
        return code



class ReActRefactorer:
    """A simplified ReAct-style orchestrator that performs iterative
    thought -> action -> observation loops to retrieve context and
    generate a final refactoring via Claude.

    This is a lightweight implementation designed to coordinate the
    existing ClaudeService and RAGService in the codebase.
    """

    def __init__(self, claude_service, rag_service, max_iterations: int = 3):
        self.claude = claude_service
        self.rag = rag_service
        self.max_iterations = max_iterations
        logger.info(f"ReActRefactorer initialized (max_iter={max_iterations})")

    async def run(self, code: str, goal, context=None, preserve_functionality: bool = True, apply_best_practices: bool = True):
        """Run the ReAct loop and return a result dict similar to ClaudeService.refactor_code.

        The loop will:
        - Ask the model to plan (THOUGHT)
        - If the plan requests retrieval, perform RAG retrieval (ACTION)
        - Feed observations back to the model and continue until it asks to refactor
        - Finally call claude_service.refactor_code to produce the final output
        """
        reasoning_steps = []
        retrieved_context = []

        for i in range(self.max_iterations):
            # Ask the model to plan next steps
            plan_prompt = f"""
You are an expert refactoring assistant. Given the goal: {goal.value if hasattr(goal, 'value') else str(goal)}, and the following code, produce a short plan of actions.

Return output in the following format:
THOUGHT: <short thought>
ACTION: <one of: RETRIEVE, REFACTOR, DONE>
DETAILS: <if RETRIEVE -> what to search for; if REFACTOR -> any constraints>

Code:
"""
            plan_prompt += "```\n" + code[:2000] + "\n```\n"

            try:
                plan_response = await self.claude.client.messages.create(
                    model=self.claude.model,
                    max_tokens=512,
                    temperature=self.claude.temperature,
                    messages=[{"role": "user", "content": plan_prompt}]
                )
                plan_text = plan_response.content[0].text
            except Exception as e:
                logger.error(f"Error while planning in ReAct loop: {e}")
                plan_text = "THOUGHT: could not plan\nACTION: REFACTOR\nDETAILS: proceed to refactor"

            reasoning_steps.append({"iteration": i + 1, "plan": plan_text})

            # Parse plan robustly (supports labelled sections, inline JSON, and plain heuristics)
            try:
                parsed = self._parse_plan_text(plan_text)
                action = parsed.get("action", "REFACTOR")
                details = parsed.get("details", "")
                thought = parsed.get("thought", "")
            except Exception as e:
                logger.warning(f"Failed to parse plan text, falling back to defaults: {e}")
                action = "REFACTOR"
                details = ""

            if action == "RETRIEVE":
                # perform RAG retrieval
                query = details or code[:500]
                try:
                    patterns = await self.rag.retrieve_patterns(code=query, goal=goal, language=(context.language.value if context else "python"), top_k=3)
                except Exception:
                    patterns = []
                retrieved_context.extend(patterns)
                reasoning_steps.append({"action": "RETRIEVE", "retrieved": [p.get("content") for p in patterns]})
                # After retrieval, continue loop so model can incorporate observations
                continue

            if action == "REFACTOR" or action == "DONE":
                # Ask the Claude service to perform final refactor with retrieved context
                try:
                    result = await self.claude.refactor_code(
                        code=code,
                        goal=goal,
                        context=context,
                        relevant_patterns=retrieved_context,
                        preserve_functionality=preserve_functionality,
                        apply_best_practices=apply_best_practices
                    )
                    # attach reasoning steps and return
                    result["reasoning_steps"] = reasoning_steps
                    return result

                except Exception as e:
                    logger.error(f"Error during final refactor call in ReActRefactorer: {e}")
                    # Fallback: return original code with error explanation
                    result = {"refactored_code": code, "changes_made": [], "explanation": f"Refactor failed: {e}", "confidence_score": 0.0, "reasoning_steps": reasoning_steps}
                    return result

        # If loop completes without producing a refactor, call refactor once
        try:
            result = await self.claude.refactor_code(
                code=code,
                goal=goal,
                context=context,
                relevant_patterns=retrieved_context,
                preserve_functionality=preserve_functionality,
                apply_best_practices=apply_best_practices
            )
            result["reasoning_steps"] = reasoning_steps
            return result
        except Exception as e:
            logger.error(f"ReActRefactorer final fallback failed: {e}")
            return {"refactored_code": code, "changes_made": [], "explanation": f"Final fallback: {e}", "confidence_score": 0.0, "reasoning_steps": reasoning_steps}

    def _parse_plan_text(self, text: str) -> Dict[str, str]:
        """Robustly parse plan text returned by the model.

        Supports:
        - JSON objects embedded in the response (first JSON object found)
        - Labeled fields like THOUGHT:, ACTION:, DETAILS: (case-insensitive)
        - Heuristic fallback detecting keywords

        Returns a dict with keys: thought, action, details
        """
        if not text:
            return {"thought": "", "action": "REFACTOR", "details": ""}

        # Try to find a JSON object in the text
        try:
            m = re.search(r"\{.*\}", text, re.S)
            if m:
                try:
                    obj = json.loads(m.group(0))
                    thought = obj.get("thought") or obj.get("THOUGHT") or ""
                    action = (obj.get("action") or obj.get("ACTION") or "").upper()
                    details = obj.get("details") or obj.get("DETAILS") or ""
                    if action:
                        return {"thought": thought, "action": action, "details": details}
                except Exception:
                    # not JSON parseable, continue
                    pass
        except Exception:
            pass

        # Extract labelled sections using regex
        def extract(label: str) -> str:
            p = re.search(rf"(?im){label}\s*:\s*(.*?)\s*(?=\n\s*[A-Z]+\s*:|\Z)", text)
            return p.group(1).strip() if p else ""

        thought = extract("THOUGHT")
        action = extract("ACTION").upper()
        details = extract("DETAILS")

        # If not found, fallback heuristics
        if not action:
            if re.search(r"\b(retriev|search|lookup|look up)\b", text, re.I):
                action = "RETRIEVE"
            elif re.search(r"\b(refactor|reformat|improv|change)\b", text, re.I):
                action = "REFACTOR"
            elif re.search(r"\b(done|finish|complete)\b", text, re.I):
                action = "DONE"
            else:
                action = "REFACTOR"

        return {"thought": thought, "action": action, "details": details}
