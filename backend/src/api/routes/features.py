from fastapi import APIRouter, HTTPException, status, Depends
from typing import List, Dict, Any, Optional
from datetime import datetime

from src.api.models import (
    UserFeatures, ContextFeatures, HistoryFeatures, BatchFeatureRequest
)
from src.api.dependencies import (
    get_feature_store, track_latency, LatencyTracker
)
from src.features.feature_store import LocalFeatureStore
from src.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/v1/features", tags=["features"])


@router.get("/user/{user_id}")
async def get_user_features(
    user_id: str,
    feature_store: LocalFeatureStore = Depends(get_feature_store),
    latency_tracker: LatencyTracker = Depends(track_latency("get_user_features"))
) -> Dict[str, Any]:
    """
    Get user features by user ID
    """
    with latency_tracker:
        try:
            features = feature_store.get_user_feature(user_id)
            if features is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"User features not found for user_id: {user_id}"
                )

            return {
                "user_id": user_id,
                "features": features,
                "timestamp": datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"Error retrieving user features for {user_id}: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to retrieve user features: {str(e)}"
            )


@router.get("/context")
async def get_context_features(
    timestamp: Optional[str] = None,
    device: Optional[str] = None,
    location: Optional[str] = None,
    media: Optional[str] = None,
    browser: Optional[str] = None,
    feature_store: LocalFeatureStore = Depends(get_feature_store),
    latency_tracker: LatencyTracker = Depends(track_latency("get_context_features"))
) -> Dict[str, Any]:
    """
    Get context features based on provided parameters
    """
    with latency_tracker:
        try:
            # Parse timestamp if provided
            dt = datetime.fromisoformat(timestamp) if timestamp else datetime.now()

            context_data = {
                "timestamp": dt.isoformat(),
                "hour": dt.hour,
                "day_of_week": dt.weekday(),
                "device": device,
                "location": location,
                "media": media,
                "browser": browser
            }

            # Get context features from feature store
            # Note: This is a simplified implementation
            # In practice, you might have more sophisticated context feature generation
            features = feature_store.get_context_feature(context_data)

            return {
                "context": context_data,
                "features": features or {},
                "timestamp": datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"Error generating context features: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to generate context features: {str(e)}"
            )


@router.get("/history/{user_id}")
async def get_history_features(
    user_id: str,
    lookback_hours: int = 24,
    feature_store: LocalFeatureStore = Depends(get_feature_store),
    latency_tracker: LatencyTracker = Depends(track_latency("get_history_features"))
) -> Dict[str, Any]:
    """
    Get history features for a user
    """
    with latency_tracker:
        try:
            features = feature_store.get_history_feature(user_id, lookback_hours)
            if features is None:
                # Return empty features if no history found
                features = {
                    "recent_clicks": 0,
                    "recent_conversions": 0,
                    "avg_ctr": 0.0,
                    "avg_cvr": 0.0,
                    "sequence_features": []
                }

            return {
                "user_id": user_id,
                "lookback_hours": lookback_hours,
                "features": features,
                "timestamp": datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"Error retrieving history features for {user_id}: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to retrieve history features: {str(e)}"
            )


@router.get("/combined/{user_id}/{adslot_id}/{request_id}")
async def get_combined_features(
    user_id: str,
    adslot_id: str,
    request_id: str,
    feature_store: LocalFeatureStore = Depends(get_feature_store),
    latency_tracker: LatencyTracker = Depends(track_latency("get_combined_features"))
) -> Dict[str, Any]:
    """
    Get combined features for bidding (user + context + history)
    """
    with latency_tracker:
        try:
            features = feature_store.get_combined_feature(
                user_id=user_id,
                adslot_id=adslot_id,
                request_id=request_id
            )

            if features is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Combined features not found for user_id: {user_id}, "
                           f"adslot_id: {adslot_id}, request_id: {request_id}"
                )

            return {
                "user_id": user_id,
                "adslot_id": adslot_id,
                "request_id": request_id,
                "features": features,
                "feature_count": len(features),
                "timestamp": datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"Error retrieving combined features: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to retrieve combined features: {str(e)}"
            )


@router.post("/batch")
async def batch_feature_retrieval(
    request: BatchFeatureRequest,
    feature_store: LocalFeatureStore = Depends(get_feature_store),
    latency_tracker: LatencyTracker = Depends(track_latency("batch_feature_retrieval"))
) -> Dict[str, Any]:
    """
    Batch feature retrieval for multiple requests
    """
    with latency_tracker:
        results = []
        errors = []

        for req in request.requests:
            try:
                user_id = req.get("user_id")
                adslot_id = req.get("adslot_id")
                request_id = req.get("request_id")

                if not all([user_id, adslot_id, request_id]):
                    errors.append({
                        "request": req,
                        "error": "Missing required fields: user_id, adslot_id, request_id"
                    })
                    continue

                features = feature_store.get_combined_feature(
                    user_id=user_id,
                    adslot_id=adslot_id,
                    request_id=request_id
                )

                results.append({
                    "user_id": user_id,
                    "adslot_id": adslot_id,
                    "request_id": request_id,
                    "features": features,
                    "success": features is not None
                })

            except Exception as e:
                errors.append({
                    "request": req,
                    "error": str(e)
                })

        return {
            "results": results,
            "total_requests": len(request.requests),
            "successful": len(results),
            "errors": errors,
            "timestamp": datetime.now().isoformat()
        }


@router.put("/user/{user_id}")
async def update_user_features(
    user_id: str,
    features: Dict[str, Any],
    feature_store: LocalFeatureStore = Depends(get_feature_store),
    latency_tracker: LatencyTracker = Depends(track_latency("update_user_features"))
):
    """
    Update user features (for real-time feature updates)
    """
    with latency_tracker:
        try:
            # In a real implementation, this would update the feature store
            # For now, we'll just simulate the update
            logger.info(f"Updating user features for {user_id}: {features}")

            return {
                "status": "success",
                "user_id": user_id,
                "updated_features": list(features.keys()),
                "timestamp": datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"Error updating user features for {user_id}: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to update user features: {str(e)}"
            )


@router.get("/stats")
async def get_feature_store_stats(
    feature_store: LocalFeatureStore = Depends(get_feature_store),
    latency_tracker: LatencyTracker = Depends(track_latency("get_feature_store_stats"))
):
    """
    Get feature store statistics and health information
    """
    with latency_tracker:
        try:
            # Get basic statistics about the feature store
            stats = {
                "loaded": feature_store.loaded,
                "base_path": feature_store.base_path,
                "available_features": {
                    "user_features": len(feature_store.user_features) if feature_store.user_features else 0,
                    "context_features": len(feature_store.context_features) if feature_store.context_features else 0,
                    "history_features": len(feature_store.history_features) if feature_store.history_features else 0
                },
                "last_loaded": feature_store.loaded_at.isoformat() if hasattr(feature_store, 'loaded_at') else None,
                "timestamp": datetime.now().isoformat()
            }

            return stats

        except Exception as e:
            logger.error(f"Error getting feature store stats: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get feature store stats: {str(e)}"
            )


@router.post("/refresh")
async def refresh_feature_store(
    feature_store: LocalFeatureStore = Depends(get_feature_store),
    latency_tracker: LatencyTracker = Depends(track_latency("refresh_feature_store"))
):
    """
    Refresh/reload the feature store data
    """
    with latency_tracker:
        try:
            feature_store.load()
            logger.info("Feature store refreshed successfully")

            return {
                "status": "success",
                "message": "Feature store refreshed successfully",
                "timestamp": datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"Error refreshing feature store: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to refresh feature store: {str(e)}"
            )