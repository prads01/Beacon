"""
Real-time benchmarking and auto-apply refactor tool.

This service:
- Asks Claude to generate a minimal, deterministic invocation harness for a target function
- Benchmarks original and refactored code (execution time, memory)
- Estimates cyclomatic complexity before/after
- Computes a composite score and renders an ASCII comparison chart
- If score passes a threshold, returns an "apply" signal and persists a summary record

Optimized for Python; other languages can be extended later.
"""

from __future__ import annotations

import os
import re
import json
import ast
from typing import Any, Dict, Optional, Tuple
from datetime import datetime

from app.utils.logger import get_logger
from app.models.schemas import (
    BenchmarkMetrics,
    BenchmarkComparison,
)
from app.services.claude_service import ClaudeService
from app.services.benchmark_runner import BenchmarkRunner


logger = get_logger(__name__)


class RealTimeBenchmarkService:
    """End-to-end benchmark + scoring + apply gate for refactors."""

    def __init__(self, claude_service: ClaudeService | None = None, runner: BenchmarkRunner | None = None):
        self.claude = claude_service or ClaudeService()
        self.runner = runner or BenchmarkRunner()
        self.history_path = os.getenv("BENCHMARK_HISTORY_PATH", "backend/app/data/benchmark_history.jsonl")

    async def run(
        self,
        original_code: str,
        refactored_code: Optional[str] = None,
        function_name: Optional[str] = None,
        iterations: int = 5,
        language: str = "python",
        score_threshold: float = 0.6,
        final_integrated_code: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Benchmark original vs refactored; compute score; optionally apply.

        Args:
            original_code: Original source code containing the function
            refactored_code: Candidate refactored code (if None, uses Claude to refactor)
            function_name: Optional function name to target
            iterations: Benchmark iterations
            language: Programming language (python supported)
            score_threshold: Apply threshold for composite score (0-1)
            final_integrated_code: Optional final file code after full integration

        Returns:
            Dict with metrics, complexities, score, ascii_chart, apply flag, persisted record info.
        """
        if language.lower() != "python":
            raise ValueError("RealTimeBenchmarkService currently supports Python only")

        # Build a single harness (from original) to ensure fair comparison
        harness = await self._ask_minimal_harness(original_code, function_name=function_name)

        # Compose runnable modules
        original_module = self._compose_with_harness(original_code, harness)

        # If no refactored code is provided, ask Claude to refactor for performance
        explanation = ""
        if refactored_code is None:
            try:
                from app.models.schemas import RefactoringGoalEnum
                result = await self.claude.refactor_code(
                    code=original_code,
                    goal=RefactoringGoalEnum.PERFORMANCE,
                    context=None,
                    relevant_patterns=[],
                    preserve_functionality=True,
                    apply_best_practices=True,
                )
                refactored_code = result.get("refactored_code", original_code)
                explanation = result.get("explanation", "")
            except Exception as e:
                logger.warning(f"Claude refactor failed, using original: {e}")
                refactored_code = original_code

        refactored_module = self._compose_with_harness(refactored_code, harness)

        # Benchmark both
        original_metrics = await self.runner.run_benchmark(
            code=original_module,
            iterations=iterations,
            language=language,
            test_input=None,
        )
        refactored_metrics = await self.runner.run_benchmark(
            code=refactored_module,
            iterations=iterations,
            language=language,
            test_input=None,
        )

        # Complexity estimates on the function body
        orig_c = self._estimate_cyclomatic(original_code, function_name)
        ref_c = self._estimate_cyclomatic(refactored_code, function_name)

        # Comparison + composite score
        comparison = self.runner.compare_metrics(original_metrics, refactored_metrics)
        score = self._composite_score(
            original_metrics,
            refactored_metrics,
            orig_c,
            ref_c,
        )

        # Final integrated benchmark (optional)
        final_metrics: Optional[BenchmarkMetrics] = None
        if final_integrated_code:
            final_module = self._compose_with_harness(final_integrated_code, harness)
            try:
                final_metrics = await self.runner.run_benchmark(
                    code=final_module,
                    iterations=iterations,
                    language=language,
                    test_input=None,
                )
            except Exception as e:
                logger.warning(f"Final integration benchmark failed: {e}")

        ascii_chart = self._render_ascii_chart(original_metrics, refactored_metrics, score)

        apply = score >= score_threshold and (refactored_code or "") != (original_code or "")

        record = {
            "timestamp": datetime.utcnow().isoformat(),
            "function_name": function_name,
            "iterations": iterations,
            "metrics": {
                "original": original_metrics.dict() if hasattr(original_metrics, "dict") else original_metrics.__dict__,
                "refactored": refactored_metrics.dict() if hasattr(refactored_metrics, "dict") else refactored_metrics.__dict__,
                "final": final_metrics.dict() if final_metrics else None,
            },
            "complexity": {"before": orig_c, "after": ref_c},
            "comparison": comparison.dict() if hasattr(comparison, "dict") else comparison.__dict__,
            "score": round(score, 3),
            "apply": apply,
            "explanation": explanation or self._default_explanation(comparison, orig_c, ref_c),
        }

        self._persist_record(record)

        return {
            "original_metrics": record["metrics"]["original"],
            "refactored_metrics": record["metrics"]["refactored"],
            "final_metrics": record["metrics"]["final"],
            "complexity_before": orig_c,
            "complexity_after": ref_c,
            "comparison": record["comparison"],
            "score": record["score"],
            "apply": apply,
            "refactored_code": refactored_code if apply else original_code,
            "ascii_chart": ascii_chart,
            "explanation": record["explanation"],
        }

    async def _ask_minimal_harness(self, code: str, function_name: Optional[str]) -> str:
        """Ask Claude for a minimal deterministic harness that calls the function once.

        Returns Python code string to be appended to the module for execution.
        """
        try:
            fname = function_name or self._guess_function_name(code) or "<unknown>"
            prompt = f"""
You are an expert Python engineer.
Given the following function code, produce the smallest deterministic Python snippet that:
- defines minimal sample inputs
- calls the function `{fname}` exactly once
- performs no file/network I/O, randomness, prints kept minimal
- raises on error

Return ONLY a Python code block.

Function code:
```
{code[:3000]}
```
"""
            resp = await self.claude.client.messages.create(
                model=self.claude.model,
                max_tokens=400,
                temperature=0.1,
                messages=[{"role": "user", "content": prompt}],
            )
            text = resp.content[0].text
            harness = self._first_code_block(text) or ""
            if not harness:
                # Fallback: naive call if we can guess signature with no args
                harness = f"\n# Auto harness fallback\ntry:\n    {fname}()\nexcept Exception as e:\n    raise\n"
            return harness
        except Exception as e:
            logger.warning(f"Harness generation failed: {e}")
            return "\n# Harness generation failed; no-op call.\n"

    def _compose_with_harness(self, module_code: str, harness: str) -> str:
        return f"{module_code}\n\n# --- AUTOGENERATED HARNESS ---\n{harness}\n"

    def _first_code_block(self, text: str) -> Optional[str]:
        if not text:
            return None
        parts = text.split("```")
        if len(parts) < 2:
            return None
        code = parts[1].strip()
        # Strip language header if present
        if code.startswith(("python\n", "py\n")):
            code = "\n".join(code.splitlines()[1:])
        return code.strip()

    def _guess_function_name(self, code: str) -> Optional[str]:
        try:
            tree = ast.parse(code)
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    return node.name
        except Exception:
            pass
        # Fallback regex
        m = re.search(r"def\s+(\w+)\s*\(", code)
        return m.group(1) if m else None

    def _estimate_cyclomatic(self, code: str, function_name: Optional[str]) -> int:
        """Estimate cyclomatic complexity (quick AST pass)."""
        try:
            tree = ast.parse(code)
        except Exception:
            return 1

        targets = []
        if function_name:
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef) and node.name == function_name:
                    targets.append(node)
                    break
        if not targets:
            targets = [tree]

        def count(node: ast.AST) -> int:
            c = 1
            for n in ast.walk(node):
                if isinstance(n, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.Try, ast.ExceptHandler, ast.IfExp)):
                    c += 1
                elif isinstance(n, ast.BoolOp):
                    c += max(0, len(n.values) - 1)
                elif isinstance(n, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
                    c += 1
            return c

        return max(count(t) for t in targets)

    def _composite_score(
        self,
        orig: BenchmarkMetrics,
        ref: BenchmarkMetrics,
        orig_c: int,
        ref_c: int,
    ) -> float:
        # Time improvement (capped)
        time_speedup = (orig.execution_time_ms / ref.execution_time_ms) if ref.execution_time_ms > 0 else 1.0
        time_component = min(1.0, time_speedup / 2.0)  # 2x speedup -> 1.0

        # Memory improvement
        mem_improve = 0.0
        if orig.memory_usage_mb > 0:
            mem_improve = max(0.0, (orig.memory_usage_mb - ref.memory_usage_mb) / orig.memory_usage_mb)
        mem_component = min(1.0, mem_improve)

        # Complexity reduction
        comp_component = 0.0
        if orig_c > 0:
            comp_component = max(0.0, (orig_c - ref_c) / float(orig_c))

        # Weighted sum (time > complexity > memory)
        score = 0.6 * time_component + 0.3 * comp_component + 0.1 * mem_component
        return max(0.0, min(1.0, score))

    def _default_explanation(self, cmp: BenchmarkComparison, orig_c: int, ref_c: int) -> str:
        parts = []
        if cmp.is_faster:
            parts.append(f"Time improved by {round((1-1/max(cmp.speedup_factor,1)) * 100, 1)}% (x{cmp.speedup_factor}).")
        else:
            parts.append("No runtime speed improvement detected.")
        if cmp.is_more_efficient:
            parts.append(f"Memory reduced by {abs(cmp.memory_improvement_percent)}%.")
        if ref_c < orig_c:
            parts.append(f"Cyclomatic complexity reduced ({orig_c} -> {ref_c}).")
        return " ".join(parts) or "Benchmark comparison generated."

    def _render_ascii_chart(
        self,
        original: BenchmarkMetrics,
        refactored: BenchmarkMetrics,
        score: float,
    ) -> str:
        def bar(value: float, max_value: float, width: int = 30, invert: bool = False) -> str:
            if max_value <= 0:
                return "".ljust(width)
            ratio = min(1.0, value / max_value)
            if invert:
                ratio = 1.0 - ratio
            filled = int(ratio * width)
            return ("#" * filled) + ("." * (width - filled))

        max_time = max(original.execution_time_ms, refactored.execution_time_ms, 1.0)
        max_mem = max(original.memory_usage_mb, refactored.memory_usage_mb, 0.001)

        lines = []
        lines.append("Performance Comparison")
        lines.append(f"Time (ms)    | orig {bar(original.execution_time_ms, max_time)} {original.execution_time_ms:.2f}")
        lines.append(f"             | ref  {bar(refactored.execution_time_ms, max_time)} {refactored.execution_time_ms:.2f}")
        lines.append(f"Memory (MB)  | orig {bar(original.memory_usage_mb, max_mem)} {original.memory_usage_mb:.3f}")
        lines.append(f"             | ref  {bar(refactored.memory_usage_mb, max_mem)} {refactored.memory_usage_mb:.3f}")
        lines.append(f"Score        | {bar(score, 1.0)} {score:.3f}")
        return "\n".join(lines)

    def _persist_record(self, record: Dict[str, Any]) -> None:
        try:
            os.makedirs(os.path.dirname(self.history_path), exist_ok=True)
            with open(self.history_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(record) + "\n")
        except Exception as e:
            logger.warning(f"Failed to persist benchmark record: {e}")

