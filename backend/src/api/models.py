from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Union, Any
from datetime import datetime
from enum import Enum


class BidStrategyType(str, Enum):
    RULE = "rule"
    BANDIT = "bandit"
    RL = "rl"


class CampaignStatus(str, Enum):
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"


class ModelType(str, Enum):
    CTR = "ctr"
    CVR = "cvr"
    RL = "rl"
    BANDIT = "bandit"


class TrainingStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


# Request/Response Models for Bidding
class BidRequest(BaseModel):
    user_id: str
    adslot_id: str
    request_id: str
    timestamp: Optional[datetime] = None
    device: Optional[str] = None
    location: Optional[str] = None
    media: Optional[str] = None
    browser: Optional[str] = None
    floor_price: Optional[float] = 0.0
    campaign_id: Optional[str] = None


class BidResponse(BaseModel):
    bid: float
    request_id: str
    campaign_id: Optional[str] = None
    strategy: str
    confidence: Optional[float] = None
    features_used: Optional[Dict[str, Any]] = None
    latency_ms: Optional[float] = None


class BatchBidRequest(BaseModel):
    requests: List[BidRequest]
    max_parallel: Optional[int] = 10


class BatchBidResponse(BaseModel):
    responses: List[BidResponse]
    total_requests: int
    successful_bids: int
    avg_latency_ms: float


# Campaign Management Models
class BudgetConfig(BaseModel):
    daily_limit: float
    segment_strategy: str = "hourly"
    segment_weights: Optional[List[float]] = None
    control_method: str = "pacing"
    alpha: float = 0.1


class Campaign(BaseModel):
    id: str
    name: str
    status: CampaignStatus
    budget_config: BudgetConfig
    target_ctr: Optional[float] = None
    target_cvr: Optional[float] = None
    created_at: datetime
    updated_at: datetime


class CampaignCreate(BaseModel):
    name: str
    budget_config: BudgetConfig
    target_ctr: Optional[float] = None
    target_cvr: Optional[float] = None


class CampaignUpdate(BaseModel):
    name: Optional[str] = None
    status: Optional[CampaignStatus] = None
    budget_config: Optional[BudgetConfig] = None
    target_ctr: Optional[float] = None
    target_cvr: Optional[float] = None


class BudgetStatus(BaseModel):
    campaign_id: str
    daily_limit: float
    spent_today: float
    remaining: float
    pacing_ratio: float
    hourly_spending: List[float]
    is_over_budget: bool


# Feature Store Models
class UserFeatures(BaseModel):
    user_id: str
    age: Optional[int] = None
    gender: Optional[str] = None
    segments: Optional[List[str]] = None
    embeddings: Optional[List[float]] = None
    last_active: Optional[datetime] = None


class ContextFeatures(BaseModel):
    timestamp: datetime
    hour: int
    day_of_week: int
    device: Optional[str] = None
    location: Optional[str] = None
    media: Optional[str] = None
    browser: Optional[str] = None


class HistoryFeatures(BaseModel):
    user_id: str
    recent_clicks: int
    recent_conversions: int
    avg_ctr: float
    avg_cvr: float
    sequence_features: Optional[List[float]] = None


class BatchFeatureRequest(BaseModel):
    requests: List[Dict[str, str]]


# Model Management Models
class ModelInfo(BaseModel):
    model_type: ModelType
    version: str
    status: TrainingStatus
    performance_metrics: Optional[Dict[str, float]] = None
    trained_at: Optional[datetime] = None
    deployed_at: Optional[datetime] = None


class TrainingRequest(BaseModel):
    model_type: ModelType
    config: Dict[str, Any]
    data_path: Optional[str] = None


class TrainingStatus(BaseModel):
    job_id: str
    model_type: ModelType
    status: TrainingStatus
    progress: float
    metrics: Optional[Dict[str, float]] = None
    started_at: datetime
    estimated_completion: Optional[datetime] = None


# Analytics Models
class PerformanceMetrics(BaseModel):
    campaign_id: Optional[str] = None
    time_range: Dict[str, datetime]
    impressions: int
    clicks: int
    conversions: int
    spend: float
    revenue: float
    ctr: float
    cvr: float
    cpc: float
    cpa: float
    roi: float


class BidLandscapeData(BaseModel):
    media: Optional[str] = None
    location: Optional[str] = None
    time_range: Dict[str, datetime]
    price_distribution: Dict[str, float]
    win_rate_curve: List[Dict[str, float]]
    avg_clearing_price: float


# Simulation Models
class SimulationConfig(BaseModel):
    episodes: int = 1000
    max_steps_per_episode: int = 1000
    strategy: BidStrategyType
    budget_limit: float
    data_path: str


class SimulationRequest(BaseModel):
    name: str
    config: SimulationConfig


class SimulationResult(BaseModel):
    sim_id: str
    name: str
    status: str
    total_reward: float
    total_cost: float
    win_rate: float
    avg_bid: float
    metrics: Dict[str, float]
    created_at: datetime
    completed_at: Optional[datetime] = None


# A/B Testing Models
class ABTestConfig(BaseModel):
    name: str
    control_strategy: BidStrategyType
    treatment_strategy: BidStrategyType
    traffic_split: float = 0.5
    duration_days: int = 7
    success_metric: str = "roi"


class ABTestResult(BaseModel):
    test_id: str
    name: str
    status: str
    control_performance: PerformanceMetrics
    treatment_performance: PerformanceMetrics
    statistical_significance: Optional[float] = None
    recommendation: Optional[str] = None


# Health and Monitoring Models
class HealthCheck(BaseModel):
    status: str
    timestamp: datetime
    services: Dict[str, str]
    latency_ms: float
    memory_usage: float
    cpu_usage: float


class LatencyMetrics(BaseModel):
    endpoint: str
    avg_latency_ms: float
    p50_latency_ms: float
    p95_latency_ms: float
    p99_latency_ms: float
    request_count: int
    error_rate: float
    time_range: Dict[str, datetime]


# Strategy Configuration Models
class BidStrategyConfig(BaseModel):
    strategy_type: BidStrategyType
    max_bid: float = 10.0
    model_settings: Optional[Dict[str, Any]] = None
    constraints: Optional[Dict[str, Any]] = None


class StrategyUpdate(BaseModel):
    strategy_type: Optional[BidStrategyType] = None
    max_bid: Optional[float] = None
    model_settings: Optional[Dict[str, Any]] = None
    constraints: Optional[Dict[str, Any]] = None