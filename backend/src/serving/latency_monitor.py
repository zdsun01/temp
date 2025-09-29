import time
import logging
from functools import wraps
from typing import Dict, List
from collections import defaultdict

logger = logging.getLogger("latency")
logging.basicConfig(level=logging.INFO)


class LatencyMonitor:
    """Monitor and record latency metrics for API endpoints"""

    def __init__(self, threshold_ms: float = 200, log_path: str = None):
        self.threshold_ms = threshold_ms
        self.log_path = log_path
        self.metrics = defaultdict(list)  # endpoint -> list of latencies

    def record_latency(self, endpoint: str, latency_ms: float):
        """Record latency for an endpoint"""
        self.metrics[endpoint].append(latency_ms)

        if latency_ms > self.threshold_ms:
            logger.warning(f"[Latency] {endpoint} took {latency_ms:.1f} ms (exceeds {self.threshold_ms} ms)")
        else:
            logger.info(f"[Latency] {endpoint} took {latency_ms:.1f} ms")

    def get_metrics(self, endpoint: str = None) -> Dict:
        """Get latency metrics for endpoint(s)"""
        if endpoint:
            latencies = self.metrics.get(endpoint, [])
            if not latencies:
                return {}

            return {
                "endpoint": endpoint,
                "count": len(latencies),
                "avg_ms": sum(latencies) / len(latencies),
                "min_ms": min(latencies),
                "max_ms": max(latencies)
            }

        # Return all metrics
        result = {}
        for ep, latencies in self.metrics.items():
            if latencies:
                result[ep] = {
                    "count": len(latencies),
                    "avg_ms": sum(latencies) / len(latencies),
                    "min_ms": min(latencies),
                    "max_ms": max(latencies)
                }
        return result

def monitor_latency(threshold_ms=200):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            result = func(*args, **kwargs)
            duration = (time.time() - start_time) * 1000  # ms

            if duration > threshold_ms:
                logger.warning(f"[Latency] Function '{func.__name__}' took {duration:.1f} ms (exceeds {threshold_ms} ms)")
            else:
                logger.info(f"[Latency] Function '{func.__name__}' took {duration:.1f} ms")
            return result
        return wrapper
    return decorator


# Example usage
def dummy_prediction():
    time.sleep(0.15)
    return "ok"

@monitor_latency(threshold_ms=100)
def slow_fn():
    time.sleep(0.2)

if __name__ == '__main__':
    dummy_prediction()
    slow_fn()
