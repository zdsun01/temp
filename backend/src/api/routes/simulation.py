from fastapi import APIRouter, HTTPException, status, Depends, BackgroundTasks
from typing import List, Dict, Any, Optional
from datetime import datetime
import uuid
import asyncio
import random

from src.api.models import (
    SimulationConfig, SimulationRequest, SimulationResult,
    ABTestConfig, ABTestResult, BidStrategyType
)
from src.api.dependencies import (
    get_feature_store, get_model_server, get_strategy_wrapper,
    track_latency, LatencyTracker
)
from src.features.feature_store import LocalFeatureStore
from src.serving.model_server import ModelServer
from src.bidding.bid_strategy import BidStrategyWrapper
from src.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/v1/simulation", tags=["simulation"])

# In-memory storage for simulation results
simulation_results: Dict[str, SimulationResult] = {}
ab_test_results: Dict[str, ABTestResult] = {}


@router.post("/run")
async def start_simulation(
    request: SimulationRequest,
    background_tasks: BackgroundTasks,
    feature_store: LocalFeatureStore = Depends(get_feature_store),
    model_server: ModelServer = Depends(get_model_server),
    latency_tracker: LatencyTracker = Depends(track_latency("start_simulation"))
):
    """
    Start a new auction simulation
    """
    with latency_tracker:
        sim_id = f"sim_{uuid.uuid4().hex[:8]}"

        # Create simulation result record
        sim_result = SimulationResult(
            sim_id=sim_id,
            name=request.name,
            status="running",
            total_reward=0.0,
            total_cost=0.0,
            win_rate=0.0,
            avg_bid=0.0,
            metrics={},
            created_at=datetime.now()
        )

        simulation_results[sim_id] = sim_result

        # Start simulation in background
        background_tasks.add_task(
            run_simulation_task,
            sim_id,
            request.config,
            feature_store,
            model_server
        )

        logger.info(f"Started simulation {sim_id}: {request.name}")
        return {"sim_id": sim_id, "status": "started", "message": "Simulation started successfully"}


@router.get("/", response_model=List[SimulationResult])
async def list_simulations(
    status_filter: Optional[str] = None,
    latency_tracker: LatencyTracker = Depends(track_latency("list_simulations"))
):
    """
    List all simulations with optional status filtering
    """
    with latency_tracker:
        simulations = list(simulation_results.values())

        if status_filter:
            simulations = [s for s in simulations if s.status == status_filter]

        # Sort by creation time (newest first)
        simulations.sort(key=lambda x: x.created_at, reverse=True)

        return simulations


@router.get("/{sim_id}", response_model=SimulationResult)
async def get_simulation_result(
    sim_id: str,
    latency_tracker: LatencyTracker = Depends(track_latency("get_simulation_result"))
):
    """
    Get detailed results for a specific simulation
    """
    with latency_tracker:
        if sim_id not in simulation_results:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Simulation {sim_id} not found"
            )

        return simulation_results[sim_id]


@router.delete("/{sim_id}")
async def delete_simulation(
    sim_id: str,
    latency_tracker: LatencyTracker = Depends(track_latency("delete_simulation"))
):
    """
    Delete a simulation result
    """
    with latency_tracker:
        if sim_id not in simulation_results:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Simulation {sim_id} not found"
            )

        del simulation_results[sim_id]
        logger.info(f"Deleted simulation {sim_id}")

        return {"status": "success", "message": f"Simulation {sim_id} deleted"}


@router.post("/ab-test/create")
async def create_ab_test(
    config: ABTestConfig,
    background_tasks: BackgroundTasks,
    latency_tracker: LatencyTracker = Depends(track_latency("create_ab_test"))
):
    """
    Create a new A/B test comparing two bidding strategies
    """
    with latency_tracker:
        test_id = f"abtest_{uuid.uuid4().hex[:8]}"

        # Create A/B test result record
        ab_result = ABTestResult(
            test_id=test_id,
            name=config.name,
            status="running",
            control_performance=None,  # Will be populated during test
            treatment_performance=None,
            statistical_significance=None,
            recommendation=None
        )

        ab_test_results[test_id] = ab_result

        # Start A/B test in background
        background_tasks.add_task(run_ab_test_task, test_id, config)

        logger.info(f"Started A/B test {test_id}: {config.name}")
        return {"test_id": test_id, "status": "started", "message": "A/B test started successfully"}


@router.get("/ab-test/", response_model=List[ABTestResult])
async def list_ab_tests(
    status_filter: Optional[str] = None,
    latency_tracker: LatencyTracker = Depends(track_latency("list_ab_tests"))
):
    """
    List all A/B tests with optional status filtering
    """
    with latency_tracker:
        tests = list(ab_test_results.values())

        if status_filter:
            tests = [t for t in tests if t.status == status_filter]

        return tests


@router.get("/ab-test/{test_id}", response_model=ABTestResult)
async def get_ab_test_result(
    test_id: str,
    latency_tracker: LatencyTracker = Depends(track_latency("get_ab_test_result"))
):
    """
    Get A/B test results
    """
    with latency_tracker:
        if test_id not in ab_test_results:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"A/B test {test_id} not found"
            )

        return ab_test_results[test_id]


@router.post("/benchmark")
async def run_performance_benchmark(
    strategies: List[str],
    background_tasks: BackgroundTasks,
    episodes: int = 1000,
    latency_tracker: LatencyTracker = Depends(track_latency("run_performance_benchmark"))
):
    """
    Run performance benchmark comparing multiple strategies
    """
    with latency_tracker:
        benchmark_id = f"benchmark_{uuid.uuid4().hex[:8]}"

        # Start benchmark in background
        background_tasks.add_task(
            run_benchmark_task,
            benchmark_id,
            strategies,
            episodes
        )

        logger.info(f"Started benchmark {benchmark_id} with strategies: {strategies}")
        return {
            "benchmark_id": benchmark_id,
            "status": "started",
            "strategies": strategies,
            "episodes": episodes
        }


async def run_simulation_task(
    sim_id: str,
    config: SimulationConfig,
    feature_store: LocalFeatureStore,
    model_server: ModelServer
):
    """
    Background task to run auction simulation
    """
    try:
        sim_result = simulation_results[sim_id]
        logger.info(f"Running simulation {sim_id} with {config.episodes} episodes")

        # Simulate auction environment
        total_reward = 0.0
        total_cost = 0.0
        total_wins = 0
        total_bids = 0
        bid_sum = 0.0

        for episode in range(config.episodes):
            # Simulate episode
            episode_reward = 0.0
            episode_cost = 0.0
            episode_wins = 0
            episode_bids = 0

            for step in range(config.max_steps_per_episode):
                # Simulate bid decision
                if config.strategy == BidStrategyType.RULE:
                    bid_price = random.uniform(1.0, 5.0)
                elif config.strategy == BidStrategyType.BANDIT:
                    bid_price = random.uniform(2.0, 6.0)
                else:  # RL
                    bid_price = random.uniform(3.0, 7.0)

                # Simulate market price and auction outcome
                market_price = random.lognormal(1.0, 0.5)
                won = bid_price > market_price

                if won:
                    clearing_price = market_price
                    # Simulate click and conversion
                    clicked = random.random() < 0.03  # 3% CTR
                    converted = clicked and random.random() < 0.1  # 10% CVR given click

                    reward = 50.0 if converted else 0.0  # Conversion value
                    cost = clearing_price

                    episode_reward += reward - cost
                    episode_cost += cost
                    episode_wins += 1

                episode_bids += 1
                bid_sum += bid_price

            total_reward += episode_reward
            total_cost += episode_cost
            total_wins += episode_wins
            total_bids += episode_bids

            # Update progress periodically
            if episode % 100 == 0:
                progress = (episode + 1) / config.episodes
                logger.info(f"Simulation {sim_id} progress: {progress:.1%}")

            # Simulate some processing time
            await asyncio.sleep(0.001)

        # Calculate final metrics
        win_rate = total_wins / total_bids if total_bids > 0 else 0
        avg_bid = bid_sum / total_bids if total_bids > 0 else 0
        roi = (total_reward + total_cost) / total_cost if total_cost > 0 else 0

        # Update simulation result
        sim_result.status = "completed"
        sim_result.total_reward = total_reward
        sim_result.total_cost = total_cost
        sim_result.win_rate = win_rate
        sim_result.avg_bid = avg_bid
        sim_result.completed_at = datetime.now()
        sim_result.metrics = {
            "roi": roi,
            "total_impressions": total_bids,
            "total_wins": total_wins,
            "avg_clearing_price": total_cost / total_wins if total_wins > 0 else 0,
            "strategy": config.strategy
        }

        logger.info(f"Simulation {sim_id} completed successfully")

    except Exception as e:
        logger.error(f"Simulation {sim_id} failed: {e}")
        sim_result.status = "failed"
        sim_result.metrics = {"error": str(e)}


async def run_ab_test_task(test_id: str, config: ABTestConfig):
    """
    Background task to run A/B test
    """
    try:
        ab_result = ab_test_results[test_id]
        logger.info(f"Running A/B test {test_id}: {config.name}")

        # Simulate running control and treatment groups
        await asyncio.sleep(5)  # Simulate test duration

        # Generate sample performance data
        from src.api.models import PerformanceMetrics

        control_performance = PerformanceMetrics(
            time_range={"start": datetime.now(), "end": datetime.now()},
            impressions=random.randint(10000, 50000),
            clicks=random.randint(100, 2000),
            conversions=random.randint(10, 200),
            spend=random.uniform(1000, 5000),
            revenue=random.uniform(1200, 6000),
            ctr=0.02 + random.uniform(-0.005, 0.005),
            cvr=0.01 + random.uniform(-0.002, 0.002),
            cpc=random.uniform(2.0, 8.0),
            cpa=random.uniform(20.0, 80.0),
            roi=0.2 + random.uniform(-0.05, 0.05)
        )

        treatment_performance = PerformanceMetrics(
            time_range={"start": datetime.now(), "end": datetime.now()},
            impressions=random.randint(10000, 50000),
            clicks=random.randint(120, 2200),
            conversions=random.randint(15, 220),
            spend=random.uniform(1000, 5000),
            revenue=random.uniform(1500, 7000),
            ctr=0.025 + random.uniform(-0.005, 0.005),
            cvr=0.012 + random.uniform(-0.002, 0.002),
            cpc=random.uniform(2.0, 8.0),
            cpa=random.uniform(18.0, 75.0),
            roi=0.35 + random.uniform(-0.05, 0.05)
        )

        # Calculate statistical significance (simplified)
        roi_diff = treatment_performance.roi - control_performance.roi
        statistical_significance = min(0.95, abs(roi_diff) * 10)  # Simplified calculation

        # Generate recommendation
        if statistical_significance > 0.8 and roi_diff > 0.05:
            recommendation = "Implement treatment strategy - statistically significant improvement"
        elif statistical_significance > 0.8 and roi_diff < -0.05:
            recommendation = "Keep control strategy - treatment performed worse"
        else:
            recommendation = "No clear winner - consider extending test duration"

        # Update A/B test result
        ab_result.status = "completed"
        ab_result.control_performance = control_performance
        ab_result.treatment_performance = treatment_performance
        ab_result.statistical_significance = statistical_significance
        ab_result.recommendation = recommendation

        logger.info(f"A/B test {test_id} completed successfully")

    except Exception as e:
        logger.error(f"A/B test {test_id} failed: {e}")
        ab_result.status = "failed"


async def run_benchmark_task(benchmark_id: str, strategies: List[str], episodes: int):
    """
    Background task to run performance benchmark
    """
    try:
        logger.info(f"Running benchmark {benchmark_id}")

        # Simulate benchmark for each strategy
        results = {}
        for strategy in strategies:
            await asyncio.sleep(2)  # Simulate benchmark time

            # Generate benchmark results
            base_performance = {
                "rule": 0.15,
                "bandit": 0.25,
                "rl": 0.35
            }

            roi = base_performance.get(strategy, 0.20) + random.uniform(-0.05, 0.05)
            results[strategy] = {
                "roi": roi,
                "avg_reward": roi * 1000,
                "win_rate": 0.3 + roi * 0.5,
                "episodes": episodes
            }

        # Store benchmark results
        simulation_results[benchmark_id] = SimulationResult(
            sim_id=benchmark_id,
            name=f"Benchmark: {', '.join(strategies)}",
            status="completed",
            total_reward=sum(r["avg_reward"] for r in results.values()),
            total_cost=episodes * 100,
            win_rate=sum(r["win_rate"] for r in results.values()) / len(results),
            avg_bid=random.uniform(3.0, 5.0),
            metrics=results,
            created_at=datetime.now(),
            completed_at=datetime.now()
        )

        logger.info(f"Benchmark {benchmark_id} completed successfully")

    except Exception as e:
        logger.error(f"Benchmark {benchmark_id} failed: {e}")