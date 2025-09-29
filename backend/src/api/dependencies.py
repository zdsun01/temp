from fastapi import Depends, HTTPException, status
from typing import Optional
import time
from src.serving.model_server import ModelServer
from src.features.feature_store import LocalFeatureStore
from src.bidding.bid_strategy import BidStrategyWrapper
from src.serving.latency_monitor import LatencyMonitor
from src.utils.helpers import load_config
from src.utils.logger import get_logger


logger = get_logger(__name__)

# Global instances (initialized at startup)
_feature_store: Optional[LocalFeatureStore] = None
_model_server: Optional[ModelServer] = None
_strategy_wrapper: Optional[BidStrategyWrapper] = None
_latency_monitor: Optional[LatencyMonitor] = None


def initialize_dependencies():
    """Initialize all dependencies at application startup"""
    global _feature_store, _model_server, _strategy_wrapper, _latency_monitor

    try:
        # Load configurations
        serving_config = load_config("config/serving.yaml")
        budget_config = load_config("config/budget.yaml")

        # Initialize feature store
        _feature_store = LocalFeatureStore(
            base_path=serving_config["feature_store"]["path"]
        )
        _feature_store.load()

        # Initialize model server
        _model_server = ModelServer(
            checkpoint_dir=serving_config["model_server"]["checkpoint_dir"]
        )

        # Initialize bidding strategy
        _strategy_wrapper = BidStrategyWrapper(
            strategy_type=serving_config["bid"]["strategy"],
            model_dict=_model_server.get_all()
        )

        # Initialize latency monitor
        if serving_config["latency_monitor"]["enable"]:
            _latency_monitor = LatencyMonitor(
                threshold_ms=serving_config["latency_monitor"]["threshold_ms"],
                log_path=serving_config["latency_monitor"]["log_path"]
            )

        logger.info("All dependencies initialized successfully")

    except Exception as e:
        logger.error(f"Failed to initialize dependencies: {e}")
        raise


def get_feature_store() -> LocalFeatureStore:
    """Dependency for feature store"""
    if _feature_store is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Feature store not initialized"
        )
    return _feature_store


def get_model_server() -> ModelServer:
    """Dependency for model server"""
    if _model_server is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Model server not initialized"
        )
    return _model_server


def get_strategy_wrapper() -> BidStrategyWrapper:
    """Dependency for strategy wrapper"""
    if _strategy_wrapper is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Strategy wrapper not initialized"
        )
    return _strategy_wrapper


def get_latency_monitor() -> Optional[LatencyMonitor]:
    """Dependency for latency monitor (optional)"""
    return _latency_monitor


class LatencyTracker:
    """Context manager for tracking request latency"""

    def __init__(self, endpoint: str, monitor: Optional[LatencyMonitor] = None):
        self.endpoint = endpoint
        self.monitor = monitor
        self.start_time = None

    def __enter__(self):
        self.start_time = time.time()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.start_time and self.monitor:
            latency_ms = (time.time() - self.start_time) * 1000
            self.monitor.record_latency(self.endpoint, latency_ms)

    def get_latency_ms(self) -> float:
        if self.start_time:
            return (time.time() - self.start_time) * 1000
        return 0.0


def track_latency(endpoint: str):
    """Dependency for tracking endpoint latency"""
    def _track(monitor: Optional[LatencyMonitor] = Depends(get_latency_monitor)):
        return LatencyTracker(endpoint, monitor)
    return _track


def validate_request_rate():
    """Simple rate limiting validation"""
    # TODO: Implement proper rate limiting with Redis/memory cache
    pass


def authenticate_request():
    """Authentication validation (placeholder)"""
    # TODO: Implement proper authentication
    pass