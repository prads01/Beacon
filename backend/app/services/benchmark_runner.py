"""
Benchmark runner service for performance measurement.

This module provides functionality for executing code and measuring
performance metrics including execution time, memory usage, and CPU utilization.
"""

import asyncio
import time
import tracemalloc
import sys
import os
from typing import Dict, Any, Optional
from io import StringIO
from contextlib import redirect_stdout, redirect_stderr

# resource module is Unix-only, make it optional
try:
    import resource
    HAS_RESOURCE = True
except ImportError:
    HAS_RESOURCE = False

from app.models.schemas import BenchmarkMetrics, BenchmarkComparison
from app.utils.logger import get_logger

logger = get_logger(__name__)


class BenchmarkRunner:
    """
    Service for running performance benchmarks on code.

    Executes code in a controlled environment and measures
    execution time, memory usage, and other performance metrics.
    """

    def __init__(self):
        """Initialize benchmark runner."""
        self.max_execution_time = int(os.getenv("MAX_EXECUTION_TIME", "30"))
        self.max_memory_mb = int(os.getenv("MAX_MEMORY_MB", "512"))
        logger.info("Benchmark runner initialized")

    async def run_benchmark(
        self,
        code: str,
        iterations: int,
        language: str = "python",
        test_input: Optional[Dict[str, Any]] = None
    ) -> BenchmarkMetrics:
        """
        Run performance benchmark on code.

        Args:
            code: Source code to benchmark
            iterations: Number of iterations to run
            language: Programming language
            test_input: Optional test input data

        Returns:
            BenchmarkMetrics with performance measurements
        """
        try:
            if language.lower() == "python":
                return await self._benchmark_python(code, iterations, test_input)
            else:
                # For other languages, return estimated metrics
                # TODO: Implement language-specific benchmarking
                logger.warning(f"Benchmarking not fully implemented for {language}")
                return BenchmarkMetrics(
                    execution_time_ms=100.0,
                    memory_usage_mb=10.0,
                    cpu_usage_percent=5.0,
                    peak_memory_mb=15.0
                )

        except Exception as e:
            logger.error(f"Error running benchmark: {e}")
            raise

    async def _benchmark_python(
        self,
        code: str,
        iterations: int,
        test_input: Optional[Dict[str, Any]] = None
    ) -> BenchmarkMetrics:
        """
        Benchmark Python code execution.

        Args:
            code: Python source code
            iterations: Number of iterations
            test_input: Optional test input

        Returns:
            BenchmarkMetrics with measurements
        """
        total_time = 0.0
        total_memory = 0.0
        peak_memory = 0.0

        # Prepare execution environment
        exec_globals = {}
        if test_input:
            exec_globals.update(test_input)

        # Warm-up run (not measured)
        try:
            await self._execute_python_code(code, exec_globals.copy(), timeout=self.max_execution_time)
        except Exception as e:
            logger.warning(f"Warm-up execution failed: {e}")

        # Run benchmark iterations
        for i in range(iterations):
            try:
                # Start memory tracking
                tracemalloc.start()

                # Measure execution time
                start_time = time.perf_counter()

                # Execute code
                await self._execute_python_code(
                    code,
                    exec_globals.copy(),
                    timeout=self.max_execution_time
                )

                # Measure time
                end_time = time.perf_counter()
                iteration_time = (end_time - start_time) * 1000  # Convert to ms

                # Measure memory
                current, peak = tracemalloc.get_traced_memory()
                tracemalloc.stop()

                current_mb = current / (1024 * 1024)
                peak_mb = peak / (1024 * 1024)

                # Accumulate metrics
                total_time += iteration_time
                total_memory += current_mb
                peak_memory = max(peak_memory, peak_mb)

            except asyncio.TimeoutError:
                logger.error(f"Benchmark iteration {i+1} timed out")
                tracemalloc.stop()
                raise ValueError(f"Code execution exceeded {self.max_execution_time}s timeout")
            except Exception as e:
                logger.error(f"Benchmark iteration {i+1} failed: {e}")
                tracemalloc.stop()
                raise

        # Calculate averages
        avg_time = total_time / iterations
        avg_memory = total_memory / iterations

        # Estimate CPU usage based on execution time
        # This is a rough estimate; real CPU profiling would require more complex setup
        cpu_usage = min(100.0, (avg_time / 10.0))  # Rough heuristic

        return BenchmarkMetrics(
            execution_time_ms=round(avg_time, 3),
            memory_usage_mb=round(avg_memory, 3),
            cpu_usage_percent=round(cpu_usage, 2),
            peak_memory_mb=round(peak_memory, 3)
        )

    async def _execute_python_code(
        self,
        code: str,
        exec_globals: Dict[str, Any],
        timeout: int
    ) -> None:
        """
        Execute Python code with timeout and output capture.

        Args:
            code: Python code to execute
            exec_globals: Global variables for execution
            timeout: Timeout in seconds
        """
        # Capture stdout/stderr
        stdout_capture = StringIO()
        stderr_capture = StringIO()

        async def _run():
            with redirect_stdout(stdout_capture), redirect_stderr(stderr_capture):
                try:
                    # Compile and execute code
                    compiled_code = compile(code, '<benchmark>', 'exec')
                    exec(compiled_code, exec_globals)
                except Exception as e:
                    logger.error(f"Code execution error: {e}")
                    raise

        # Run with timeout
        try:
            await asyncio.wait_for(_run(), timeout=timeout)
        except asyncio.TimeoutError:
            logger.error(f"Code execution timed out after {timeout}s")
            raise

    def compare_metrics(
        self,
        original: BenchmarkMetrics,
        refactored: BenchmarkMetrics
    ) -> BenchmarkComparison:
        """
        Compare benchmark metrics between original and refactored code.

        Args:
            original: Metrics for original code
            refactored: Metrics for refactored code

        Returns:
            BenchmarkComparison with comparison results
        """
        # Calculate speedup factor
        if refactored.execution_time_ms > 0:
            speedup = original.execution_time_ms / refactored.execution_time_ms
        else:
            speedup = 1.0

        # Calculate memory improvement
        if original.memory_usage_mb > 0:
            memory_improvement = (
                (original.memory_usage_mb - refactored.memory_usage_mb) /
                original.memory_usage_mb * 100
            )
        else:
            memory_improvement = 0.0

        # Determine if refactored is better
        is_faster = refactored.execution_time_ms < original.execution_time_ms
        is_more_efficient = refactored.memory_usage_mb < original.memory_usage_mb

        return BenchmarkComparison(
            speedup_factor=round(speedup, 3),
            memory_improvement_percent=round(memory_improvement, 2),
            is_faster=is_faster,
            is_more_efficient=is_more_efficient
        )
