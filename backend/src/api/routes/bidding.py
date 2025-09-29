from fastapi import APIRouter, Depends, HTTPException, status
from typing import Dict, Any
import asyncio
from datetime import datetime

from src.api.models import (
    BidRequest, BidResponse, BatchBidRequest, BatchBidResponse,
    BidStrategyConfig, StrategyUpdate, BidStrategyType
)
from src.api.dependencies import (
    get_feature_store, get_strategy_wrapper, track_latency, LatencyTracker
)
from src.features.feature_store import LocalFeatureStore
from src.bidding.bid_strategy import BidStrategyWrapper
from src.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/v1/bid", tags=["bidding"])


@router.post("/", response_model=BidResponse)
async def bid(
    request: BidRequest,
    feature_store: LocalFeatureStore = Depends(get_feature_store),
    strategy: BidStrategyWrapper = Depends(get_strategy_wrapper),
    latency_tracker: LatencyTracker = Depends(track_latency("bid"))
):
    """
    Real-time bidding endpoint - returns bid price for a single request
    """
    try:
        with latency_tracker:
            # Get combined features
            features = feature_store.get_combined_feature(
                user_id=request.user_id,
                adslot_id=request.adslot_id,
                request_id=request.request_id
            )

            if features is None:
                return BidResponse(
                    bid=0.0,
                    request_id=request.request_id,
                    strategy="none",
                    confidence=0.0,
                    latency_ms=latency_tracker.get_latency_ms()
                )

            # Get bid from strategy
            bid_price = strategy.bid(features)

            return BidResponse(
                bid=bid_price,
                request_id=request.request_id,
                campaign_id=request.campaign_id,
                strategy=strategy.strategy_type,
                features_used=features,
                latency_ms=latency_tracker.get_latency_ms()
            )

    except Exception as e:
        logger.error(f"Bidding error for request {request.request_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Bidding failed: {str(e)}"
        )


@router.post("/batch", response_model=BatchBidResponse)
async def batch_bid(
    request: BatchBidRequest,
    feature_store: LocalFeatureStore = Depends(get_feature_store),
    strategy: BidStrategyWrapper = Depends(get_strategy_wrapper),
    latency_tracker: LatencyTracker = Depends(track_latency("batch_bid"))
):
    """
    Batch bidding endpoint - processes multiple bid requests in parallel
    """
    try:
        with latency_tracker:

            async def process_single_bid(bid_req: BidRequest) -> BidResponse:
                try:
                    features = feature_store.get_combined_feature(
                        user_id=bid_req.user_id,
                        adslot_id=bid_req.adslot_id,
                        request_id=bid_req.request_id
                    )

                    if features is None:
                        return BidResponse(
                            bid=0.0,
                            request_id=bid_req.request_id,
                            strategy="none"
                        )

                    bid_price = strategy.bid(features)
                    return BidResponse(
                        bid=bid_price,
                        request_id=bid_req.request_id,
                        campaign_id=bid_req.campaign_id,
                        strategy=strategy.strategy_type
                    )
                except Exception as e:
                    logger.error(f"Error processing bid request {bid_req.request_id}: {e}")
                    return BidResponse(
                        bid=0.0,
                        request_id=bid_req.request_id,
                        strategy="error"
                    )

            # Process requests in parallel with concurrency limit
            semaphore = asyncio.Semaphore(request.max_parallel)

            async def bounded_process(bid_req: BidRequest):
                async with semaphore:
                    return await process_single_bid(bid_req)

            responses = await asyncio.gather(
                *[bounded_process(bid_req) for bid_req in request.requests]
            )

            successful_bids = sum(1 for r in responses if r.bid > 0)

            return BatchBidResponse(
                responses=responses,
                total_requests=len(request.requests),
                successful_bids=successful_bids,
                avg_latency_ms=latency_tracker.get_latency_ms()
            )

    except Exception as e:
        logger.error(f"Batch bidding error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Batch bidding failed: {str(e)}"
        )


@router.get("/strategy", response_model=BidStrategyConfig)
async def get_strategy(
    strategy: BidStrategyWrapper = Depends(get_strategy_wrapper)
):
    """
    Get current bidding strategy configuration
    """
    return BidStrategyConfig(
        strategy_type=BidStrategyType(strategy.strategy_type),
        max_bid=strategy.model_dict.get("max_bid", 10.0),
        model_settings=strategy.model_dict
    )


@router.put("/strategy")
async def update_strategy(
    update: StrategyUpdate,
    strategy: BidStrategyWrapper = Depends(get_strategy_wrapper)
):
    """
    Update bidding strategy configuration
    """
    try:
        if update.strategy_type:
            strategy.strategy_type = update.strategy_type.value

        if update.max_bid:
            strategy.model_dict["max_bid"] = update.max_bid

        if update.model_settings:
            strategy.model_dict.update(update.model_settings)

        logger.info(f"Strategy updated: {update.dict(exclude_none=True)}")
        return {"status": "success", "message": "Strategy updated successfully"}

    except Exception as e:
        logger.error(f"Strategy update error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Strategy update failed: {str(e)}"
        )


@router.post("/test")
async def test_bid(
    test_request: Dict[str, Any],
    feature_store: LocalFeatureStore = Depends(get_feature_store),
    strategy: BidStrategyWrapper = Depends(get_strategy_wrapper)
):
    """
    Test endpoint for debugging bidding logic with custom features
    """
    try:
        # Use provided features directly or generate from IDs
        if "features" in test_request:
            features = test_request["features"]
        else:
            features = feature_store.get_combined_feature(
                user_id=test_request.get("user_id", "test_user"),
                adslot_id=test_request.get("adslot_id", "test_slot"),
                request_id=test_request.get("request_id", "test_request")
            )

        if features is None:
            return {"error": "Features not found"}

        bid_price = strategy.bid(features)

        return {
            "bid": bid_price,
            "strategy": strategy.strategy_type,
            "features": features,
            "timestamp": datetime.now().isoformat()
        }

    except Exception as e:
        logger.error(f"Test bid error: {e}")
        return {"error": str(e)}