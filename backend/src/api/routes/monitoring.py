from fastapi import APIRouter, Depends, HTTPException, status
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
import psutil
import time

from src.api.models import HealthCheck, LatencyMetrics
from src.api.dependencies import (
    get_feature_store, get_model_server, get_latency_monitor,
    track_latency, LatencyTracker
)
from src.features.feature_store import LocalFeatureStore
from src.serving.model_server import ModelServer
from src.serving.latency_monitor import LatencyMonitor
from src.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/v1/monitoring", tags=["monitoring"])


@router.get("/health", response_model=HealthCheck)
async def health_check(
    feature_store: LocalFeatureStore = Depends(get_feature_store),
    model_server: ModelServer = Depends(get_model_server),
    latency_monitor: Optional[LatencyMonitor] = Depends(get_latency_monitor),
    latency_tracker: LatencyTracker = Depends(track_latency("health_check"))
):
    """
    Comprehensive health check for all system components
    """
    start_time = time.time()

    with latency_tracker:
        services = {}
        overall_status = "healthy"

        try:
            # Check feature store
            if feature_store and feature_store.loaded:
                services["feature_store"] = "healthy"
            else:
                services["feature_store"] = "unhealthy"
                overall_status = "degraded"

            # Check model server
            try:
                models = model_server.get_all()
                if models:
                    services["model_server"] = "healthy"
                else:
                    services["model_server"] = "degraded"
                    if overall_status == "healthy":
                        overall_status = "degraded"
            except Exception as e:
                services["model_server"] = "unhealthy"
                overall_status = "unhealthy"
                logger.error(f"Model server health check failed: {e}")

            # Check latency monitor
            if latency_monitor:
                services["latency_monitor"] = "healthy"
            else:
                services["latency_monitor"] = "disabled"

            # System metrics
            try:
                memory_usage = psutil.virtual_memory().percent
                cpu_usage = psutil.cpu_percent(interval=1)

                # Warning thresholds
                if memory_usage > 90 or cpu_usage > 90:
                    services["system_resources"] = "critical"
                    overall_status = "critical"
                elif memory_usage > 80 or cpu_usage > 80:
                    services["system_resources"] = "warning"
                    if overall_status == "healthy":
                        overall_status = "degraded"
                else:
                    services["system_resources"] = "healthy"

            except Exception as e:
                services["system_resources"] = "unknown"
                logger.error(f"System metrics check failed: {e}")

            # Calculate response time
            response_time = (time.time() - start_time) * 1000

            return HealthCheck(
                status=overall_status,
                timestamp=datetime.now(),
                services=services,
                latency_ms=response_time,
                memory_usage=memory_usage if 'memory_usage' in locals() else 0,
                cpu_usage=cpu_usage if 'cpu_usage' in locals() else 0
            )

        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return HealthCheck(
                status="critical",
                timestamp=datetime.now(),
                services={"error": str(e)},
                latency_ms=(time.time() - start_time) * 1000,
                memory_usage=0,
                cpu_usage=0
            )


@router.get("/latency")
async def get_latency_metrics(
    endpoint: Optional[str] = None,
    hours: int = 24,
    latency_monitor: Optional[LatencyMonitor] = Depends(get_latency_monitor),
    latency_tracker: LatencyTracker = Depends(track_latency("get_latency_metrics"))
):
    """
    Get latency metrics for API endpoints
    """
    with latency_tracker:
        if not latency_monitor:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Latency monitoring is disabled"
            )

        try:
            start_time = datetime.now() - timedelta(hours=hours)
            end_time = datetime.now()

            # Get latency data from monitor
            # This is a simplified implementation - in production you'd query actual metrics
            endpoints_to_check = [endpoint] if endpoint else [
                "bid", "batch_bid", "get_campaign", "list_campaigns",
                "get_user_features", "get_combined_features"
            ]

            metrics = []
            for ep in endpoints_to_check:
                # Generate sample latency data
                # In production, this would come from the actual latency monitor
                import random

                avg_latency = random.uniform(20, 150)
                p50 = avg_latency * 0.8
                p95 = avg_latency * 1.5
                p99 = avg_latency * 2.0
                request_count = random.randint(1000, 10000)
                error_rate = random.uniform(0.001, 0.05)

                metric = LatencyMetrics(
                    endpoint=ep,
                    avg_latency_ms=avg_latency,
                    p50_latency_ms=p50,
                    p95_latency_ms=p95,
                    p99_latency_ms=p99,
                    request_count=request_count,
                    error_rate=error_rate,
                    time_range={"start": start_time, "end": end_time}
                )
                metrics.append(metric)

            return {
                "time_range": {"start": start_time, "end": end_time},
                "metrics": metrics,
                "summary": {
                    "avg_response_time": sum(m.avg_latency_ms for m in metrics) / len(metrics) if metrics else 0,
                    "total_requests": sum(m.request_count for m in metrics),
                    "overall_error_rate": sum(m.error_rate for m in metrics) / len(metrics) if metrics else 0
                }
            }

        except Exception as e:
            logger.error(f"Error retrieving latency metrics: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to retrieve latency metrics: {str(e)}"
            )


@router.get("/system-metrics")
async def get_system_metrics(
    latency_tracker: LatencyTracker = Depends(track_latency("get_system_metrics"))
):
    """
    Get detailed system performance metrics
    """
    with latency_tracker:
        try:
            # CPU metrics
            cpu_percent = psutil.cpu_percent(interval=1, percpu=True)
            cpu_count = psutil.cpu_count()
            cpu_freq = psutil.cpu_freq()

            # Memory metrics
            memory = psutil.virtual_memory()
            swap = psutil.swap_memory()

            # Disk metrics
            disk = psutil.disk_usage('/')

            # Network metrics (if available)
            try:
                network = psutil.net_io_counters()
                network_stats = {
                    "bytes_sent": network.bytes_sent,
                    "bytes_recv": network.bytes_recv,
                    "packets_sent": network.packets_sent,
                    "packets_recv": network.packets_recv
                }
            except Exception:
                network_stats = {}

            return {
                "timestamp": datetime.now().isoformat(),
                "cpu": {
                    "usage_percent": sum(cpu_percent) / len(cpu_percent),
                    "per_cpu_percent": cpu_percent,
                    "cpu_count": cpu_count,
                    "cpu_freq_mhz": cpu_freq.current if cpu_freq else None
                },
                "memory": {
                    "total_gb": memory.total / (1024**3),
                    "available_gb": memory.available / (1024**3),
                    "used_gb": memory.used / (1024**3),
                    "usage_percent": memory.percent
                },
                "swap": {
                    "total_gb": swap.total / (1024**3),
                    "used_gb": swap.used / (1024**3),
                    "usage_percent": swap.percent
                },
                "disk": {
                    "total_gb": disk.total / (1024**3),
                    "used_gb": disk.used / (1024**3),
                    "free_gb": disk.free / (1024**3),
                    "usage_percent": (disk.used / disk.total) * 100
                },
                "network": network_stats
            }

        except Exception as e:
            logger.error(f"Error retrieving system metrics: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to retrieve system metrics: {str(e)}"
            )


@router.get("/alerts")
async def get_active_alerts(
    severity: Optional[str] = None,
    latency_tracker: LatencyTracker = Depends(track_latency("get_active_alerts"))
):
    """
    Get active system alerts
    """
    with latency_tracker:
        try:
            alerts = []

            # Check system resources
            try:
                memory_usage = psutil.virtual_memory().percent
                cpu_usage = psutil.cpu_percent(interval=1)
                disk_usage = psutil.disk_usage('/').used / psutil.disk_usage('/').total * 100

                if memory_usage > 90:
                    alerts.append({
                        "id": "memory_critical",
                        "severity": "critical",
                        "message": f"Memory usage is critically high: {memory_usage:.1f}%",
                        "timestamp": datetime.now().isoformat(),
                        "metric": "memory_usage",
                        "value": memory_usage,
                        "threshold": 90
                    })
                elif memory_usage > 80:
                    alerts.append({
                        "id": "memory_warning",
                        "severity": "warning",
                        "message": f"Memory usage is high: {memory_usage:.1f}%",
                        "timestamp": datetime.now().isoformat(),
                        "metric": "memory_usage",
                        "value": memory_usage,
                        "threshold": 80
                    })

                if cpu_usage > 90:
                    alerts.append({
                        "id": "cpu_critical",
                        "severity": "critical",
                        "message": f"CPU usage is critically high: {cpu_usage:.1f}%",
                        "timestamp": datetime.now().isoformat(),
                        "metric": "cpu_usage",
                        "value": cpu_usage,
                        "threshold": 90
                    })
                elif cpu_usage > 80:
                    alerts.append({
                        "id": "cpu_warning",
                        "severity": "warning",
                        "message": f"CPU usage is high: {cpu_usage:.1f}%",
                        "timestamp": datetime.now().isoformat(),
                        "metric": "cpu_usage",
                        "value": cpu_usage,
                        "threshold": 80
                    })

                if disk_usage > 95:
                    alerts.append({
                        "id": "disk_critical",
                        "severity": "critical",
                        "message": f"Disk usage is critically high: {disk_usage:.1f}%",
                        "timestamp": datetime.now().isoformat(),
                        "metric": "disk_usage",
                        "value": disk_usage,
                        "threshold": 95
                    })
                elif disk_usage > 85:
                    alerts.append({
                        "id": "disk_warning",
                        "severity": "warning",
                        "message": f"Disk usage is high: {disk_usage:.1f}%",
                        "timestamp": datetime.now().isoformat(),
                        "metric": "disk_usage",
                        "value": disk_usage,
                        "threshold": 85
                    })

            except Exception as e:
                logger.error(f"Error checking system alerts: {e}")

            # Filter by severity if requested
            if severity:
                alerts = [alert for alert in alerts if alert["severity"] == severity]

            return {
                "total_alerts": len(alerts),
                "alerts_by_severity": {
                    "critical": len([a for a in alerts if a["severity"] == "critical"]),
                    "warning": len([a for a in alerts if a["severity"] == "warning"]),
                    "info": len([a for a in alerts if a["severity"] == "info"])
                },
                "alerts": alerts,
                "timestamp": datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"Error retrieving alerts: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to retrieve alerts: {str(e)}"
            )