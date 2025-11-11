"""
Lightweight benchmarking helpers using psutil and time.

Provides an async wrapper to measure execution time, memory and CPU
usage for an awaited coroutine. Returns a dict matching BenchmarkMetrics
in the Pydantic models.
"""
import asyncio
import time
from typing import Any, Awaitable, Dict
import psutil
from app.utils.logger import get_logger

logger = get_logger(__name__)


async def benchmark_async_call(coro: Awaitable[Any]) -> Dict[str, Any]:
    """Run an awaitable and collect simple CPU/memory/latency metrics.

    Returns a dict with execution_time_ms, memory_usage_mb, cpu_usage_percent, peak_memory_mb
    """
    proc = psutil.Process()

    # warm CPU measurement
    try:
        psutil.cpu_percent(interval=None)
    except Exception:
        pass

    mem_before = proc.memory_info().rss
    t0 = time.perf_counter()

    # run the coroutine
    try:
        result = await coro
    except Exception as e:
        # still measure timings on error
        result = None
        raise
    finally:
        t1 = time.perf_counter()
        mem_after = proc.memory_info().rss
        # brief CPU sample during/after
        try:
            cpu_pct = psutil.cpu_percent(interval=0.05)
        except Exception:
            cpu_pct = 0.0

    execution_time_ms = (t1 - t0) * 1000.0
    memory_usage_mb = max(0.0, (mem_after - mem_before) / (1024 * 1024))
    peak_memory_mb = max(mem_before, mem_after) / (1024 * 1024)

    metrics = {
        "execution_time_ms": round(execution_time_ms, 3),
        "memory_usage_mb": round(memory_usage_mb, 3),
        "cpu_usage_percent": round(cpu_pct, 2),
        "peak_memory_mb": round(peak_memory_mb, 3)
    }

    return {"result": result, "metrics": metrics}
