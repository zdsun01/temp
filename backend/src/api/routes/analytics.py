from fastapi import APIRouter, HTTPException, status, Depends, Query
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import random

from src.api.models import (
    PerformanceMetrics, BidLandscapeData, LatencyMetrics
)
from src.api.dependencies import (
    get_feature_store, get_model_server, track_latency, LatencyTracker
)
from src.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/v1/analytics", tags=["analytics"])


@router.get("/performance", response_model=List[PerformanceMetrics])
async def get_performance_metrics(
    campaign_id: Optional[str] = Query(None, description="Filter by campaign ID"),
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)"),
    latency_tracker: LatencyTracker = Depends(track_latency("get_performance_metrics"))
):
    """
    Get performance metrics for campaigns
    """
    with latency_tracker:
        try:
            # Parse dates
            if start_date:
                start_dt = datetime.fromisoformat(start_date)
            else:
                start_dt = datetime.now() - timedelta(days=7)

            if end_date:
                end_dt = datetime.fromisoformat(end_date)
            else:
                end_dt = datetime.now()

            # Generate sample performance data
            # In production, this would query actual campaign performance data
            metrics = []

            campaigns = ["camp_001", "camp_002", "camp_003"] if not campaign_id else [campaign_id]

            for camp_id in campaigns:
                # Generate realistic metrics
                impressions = random.randint(10000, 100000)
                clicks = int(impressions * random.uniform(0.01, 0.05))  # 1-5% CTR
                conversions = int(clicks * random.uniform(0.005, 0.02))  # 0.5-2% CVR
                spend = random.uniform(1000, 5000)
                revenue = conversions * random.uniform(30, 100)

                ctr = clicks / impressions if impressions > 0 else 0
                cvr = conversions / clicks if clicks > 0 else 0
                cpc = spend / clicks if clicks > 0 else 0
                cpa = spend / conversions if conversions > 0 else 0
                roi = (revenue - spend) / spend if spend > 0 else 0

                metric = PerformanceMetrics(
                    campaign_id=camp_id,
                    time_range={"start": start_dt, "end": end_dt},
                    impressions=impressions,
                    clicks=clicks,
                    conversions=conversions,
                    spend=spend,
                    revenue=revenue,
                    ctr=ctr,
                    cvr=cvr,
                    cpc=cpc,
                    cpa=cpa,
                    roi=roi
                )
                metrics.append(metric)

            return metrics

        except Exception as e:
            logger.error(f"Error retrieving performance metrics: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to retrieve performance metrics: {str(e)}"
            )


@router.get("/budget-pacing")
async def get_budget_pacing_analysis(
    campaign_id: Optional[str] = Query(None, description="Filter by campaign ID"),
    date: Optional[str] = Query(None, description="Date (YYYY-MM-DD), defaults to today"),
    latency_tracker: LatencyTracker = Depends(track_latency("get_budget_pacing_analysis"))
):
    """
    Get budget pacing analysis for campaigns
    """
    with latency_tracker:
        try:
            target_date = datetime.fromisoformat(date) if date else datetime.now()

            # Generate sample pacing data
            campaigns = ["camp_001", "camp_002", "camp_003"] if not campaign_id else [campaign_id]
            analysis = []

            for camp_id in campaigns:
                daily_budget = random.uniform(2000, 8000)
                spent_so_far = random.uniform(0, daily_budget * 1.2)  # May be over budget
                current_hour = target_date.hour

                # Generate hourly spending pattern
                hourly_spend = []
                total_hourly = 0
                for hour in range(24):
                    if hour <= current_hour:
                        spend = random.uniform(0, daily_budget / 24 * 1.5)
                        total_hourly += spend
                        hourly_spend.append(spend)
                    else:
                        hourly_spend.append(0)

                # Calculate pacing metrics
                expected_spend_by_now = daily_budget * (current_hour + 1) / 24
                pacing_ratio = spent_so_far / expected_spend_by_now if expected_spend_by_now > 0 else 0
                remaining_budget = max(0, daily_budget - spent_so_far)
                remaining_hours = 24 - current_hour - 1

                analysis.append({
                    "campaign_id": camp_id,
                    "date": target_date.strftime("%Y-%m-%d"),
                    "daily_budget": daily_budget,
                    "spent_so_far": spent_so_far,
                    "remaining_budget": remaining_budget,
                    "expected_spend_by_now": expected_spend_by_now,
                    "pacing_ratio": pacing_ratio,
                    "is_over_budget": spent_so_far > daily_budget,
                    "is_underspending": pacing_ratio < 0.8,
                    "is_overspending": pacing_ratio > 1.2,
                    "hourly_spending": hourly_spend,
                    "remaining_hours": remaining_hours,
                    "recommended_hourly_spend": remaining_budget / remaining_hours if remaining_hours > 0 else 0
                })

            return analysis

        except Exception as e:
            logger.error(f"Error retrieving budget pacing analysis: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to retrieve budget pacing analysis: {str(e)}"
            )


@router.get("/bid-landscape", response_model=BidLandscapeData)
async def get_bid_landscape_analysis(
    media: Optional[str] = Query(None, description="Filter by media"),
    location: Optional[str] = Query(None, description="Filter by location"),
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)"),
    latency_tracker: LatencyTracker = Depends(track_latency("get_bid_landscape_analysis"))
):
    """
    Get bid landscape analysis (market price distribution and win rates)
    """
    with latency_tracker:
        try:
            # Parse dates
            if start_date:
                start_dt = datetime.fromisoformat(start_date)
            else:
                start_dt = datetime.now() - timedelta(days=7)

            if end_date:
                end_dt = datetime.fromisoformat(end_date)
            else:
                end_dt = datetime.now()

            # Generate sample bid landscape data
            # In production, this would analyze actual market data

            # Price distribution (bins and probabilities)
            price_bins = ["0-1", "1-2", "2-3", "3-4", "4-5", "5-7", "7-10", "10+"]
            price_distribution = {}
            remaining_prob = 1.0

            for i, bin_name in enumerate(price_bins):
                if i == len(price_bins) - 1:
                    price_distribution[bin_name] = remaining_prob
                else:
                    prob = random.uniform(0.05, 0.25)
                    if remaining_prob > prob:
                        price_distribution[bin_name] = prob
                        remaining_prob -= prob
                    else:
                        price_distribution[bin_name] = remaining_prob
                        remaining_prob = 0

            # Win rate curve (bid vs win rate)
            win_rate_curve = []
            for bid_price in range(1, 11):
                # Higher bids generally have higher win rates
                base_win_rate = min(0.8, bid_price * 0.1 + random.uniform(-0.05, 0.05))
                win_rate_curve.append({
                    "bid_price": float(bid_price),
                    "win_rate": max(0.01, base_win_rate)
                })

            # Average clearing price
            avg_clearing_price = random.uniform(2.5, 4.5)

            return BidLandscapeData(
                media=media,
                location=location,
                time_range={"start": start_dt, "end": end_dt},
                price_distribution=price_distribution,
                win_rate_curve=win_rate_curve,
                avg_clearing_price=avg_clearing_price
            )

        except Exception as e:
            logger.error(f"Error retrieving bid landscape analysis: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to retrieve bid landscape analysis: {str(e)}"
            )


@router.get("/roi-analysis")
async def get_roi_analysis(
    campaign_id: Optional[str] = Query(None, description="Filter by campaign ID"),
    breakdown_by: str = Query("hour", description="Breakdown by: hour, day, campaign"),
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)"),
    latency_tracker: LatencyTracker = Depends(track_latency("get_roi_analysis"))
):
    """
    Get detailed ROI analysis with various breakdowns
    """
    with latency_tracker:
        try:
            # Parse dates
            if start_date:
                start_dt = datetime.fromisoformat(start_date)
            else:
                start_dt = datetime.now() - timedelta(days=7)

            if end_date:
                end_dt = datetime.fromisoformat(end_date)
            else:
                end_dt = datetime.now()

            roi_data = []

            if breakdown_by == "hour":
                # Hourly ROI breakdown
                for hour in range(24):
                    revenue = random.uniform(100, 1000)
                    spend = random.uniform(50, 800)
                    roi = (revenue - spend) / spend if spend > 0 else 0

                    roi_data.append({
                        "period": f"{hour:02d}:00",
                        "revenue": revenue,
                        "spend": spend,
                        "profit": revenue - spend,
                        "roi": roi,
                        "impressions": random.randint(1000, 10000),
                        "clicks": random.randint(10, 500),
                        "conversions": random.randint(1, 50)
                    })

            elif breakdown_by == "day":
                # Daily ROI breakdown
                current_date = start_dt
                while current_date <= end_dt:
                    revenue = random.uniform(500, 5000)
                    spend = random.uniform(300, 4000)
                    roi = (revenue - spend) / spend if spend > 0 else 0

                    roi_data.append({
                        "period": current_date.strftime("%Y-%m-%d"),
                        "revenue": revenue,
                        "spend": spend,
                        "profit": revenue - spend,
                        "roi": roi,
                        "impressions": random.randint(10000, 100000),
                        "clicks": random.randint(100, 5000),
                        "conversions": random.randint(10, 500)
                    })

                    current_date += timedelta(days=1)

            elif breakdown_by == "campaign":
                # Campaign ROI breakdown
                campaigns = ["camp_001", "camp_002", "camp_003"] if not campaign_id else [campaign_id]
                for camp_id in campaigns:
                    revenue = random.uniform(2000, 20000)
                    spend = random.uniform(1000, 15000)
                    roi = (revenue - spend) / spend if spend > 0 else 0

                    roi_data.append({
                        "period": camp_id,
                        "revenue": revenue,
                        "spend": spend,
                        "profit": revenue - spend,
                        "roi": roi,
                        "impressions": random.randint(50000, 500000),
                        "clicks": random.randint(500, 25000),
                        "conversions": random.randint(50, 2500)
                    })

            return {
                "breakdown_by": breakdown_by,
                "time_range": {"start": start_dt, "end": end_dt},
                "data": roi_data,
                "summary": {
                    "total_revenue": sum(d["revenue"] for d in roi_data),
                    "total_spend": sum(d["spend"] for d in roi_data),
                    "total_profit": sum(d["profit"] for d in roi_data),
                    "avg_roi": sum(d["roi"] for d in roi_data) / len(roi_data) if roi_data else 0
                }
            }

        except Exception as e:
            logger.error(f"Error retrieving ROI analysis: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to retrieve ROI analysis: {str(e)}"
            )


@router.get("/strategy-comparison")
async def get_strategy_comparison(
    strategies: List[str] = Query(["rule", "bandit", "rl"], description="Strategies to compare"),
    metric: str = Query("roi", description="Metric to compare: roi, ctr, cvr, win_rate"),
    time_period: int = Query(7, description="Time period in days"),
    latency_tracker: LatencyTracker = Depends(track_latency("get_strategy_comparison"))
):
    """
    Compare performance of different bidding strategies
    """
    with latency_tracker:
        try:
            comparison_data = []

            for strategy in strategies:
                # Generate realistic performance differences
                base_performance = {
                    "rule": {"roi": 0.15, "ctr": 0.02, "cvr": 0.008, "win_rate": 0.35},
                    "bandit": {"roi": 0.22, "ctr": 0.025, "cvr": 0.010, "win_rate": 0.42},
                    "rl": {"roi": 0.28, "ctr": 0.030, "cvr": 0.012, "win_rate": 0.45}
                }

                base = base_performance.get(strategy, base_performance["rule"])
                noise_factor = random.uniform(0.9, 1.1)

                comparison_data.append({
                    "strategy": strategy,
                    "roi": base["roi"] * noise_factor,
                    "ctr": base["ctr"] * noise_factor,
                    "cvr": base["cvr"] * noise_factor,
                    "win_rate": base["win_rate"] * noise_factor,
                    "impressions": random.randint(100000, 1000000),
                    "spend": random.uniform(5000, 50000),
                    "revenue": random.uniform(6000, 65000)
                })

            # Sort by the requested metric
            comparison_data.sort(key=lambda x: x[metric], reverse=True)

            return {
                "comparison_metric": metric,
                "time_period_days": time_period,
                "strategies": comparison_data,
                "best_strategy": comparison_data[0]["strategy"] if comparison_data else None,
                "improvement_pct": (
                    (comparison_data[0][metric] - comparison_data[-1][metric]) /
                    comparison_data[-1][metric] * 100
                ) if len(comparison_data) > 1 else 0
            }

        except Exception as e:
            logger.error(f"Error retrieving strategy comparison: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to retrieve strategy comparison: {str(e)}"
            )