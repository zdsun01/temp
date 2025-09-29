from fastapi import APIRouter, HTTPException, status, Depends
from typing import List, Dict
from datetime import datetime, timedelta
import uuid

from src.api.models import (
    Campaign, CampaignCreate, CampaignUpdate, BudgetStatus,
    CampaignStatus, BudgetConfig
)
from src.api.dependencies import get_feature_store, track_latency, LatencyTracker
from src.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/v1/campaigns", tags=["campaigns"])

# In-memory storage for demo purposes
# In production, use a proper database
campaigns_db: Dict[str, Campaign] = {}
budget_tracking: Dict[str, Dict] = {}


def initialize_sample_campaigns():
    """Initialize with sample campaign data"""
    if not campaigns_db:
        sample_campaign = Campaign(
            id="camp_001",
            name="Sample Campaign",
            status=CampaignStatus.ACTIVE,
            budget_config=BudgetConfig(
                daily_limit=5000.0,
                segment_strategy="hourly",
                control_method="pacing",
                alpha=0.1
            ),
            target_ctr=0.02,
            target_cvr=0.005,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        campaigns_db["camp_001"] = sample_campaign
        budget_tracking["camp_001"] = {
            "spent_today": 1250.0,
            "hourly_spending": [100.0] * 12 + [50.0] * 12
        }


@router.get("/", response_model=List[Campaign])
async def list_campaigns(
    status_filter: str = None,
    latency_tracker: LatencyTracker = Depends(track_latency("list_campaigns"))
):
    """
    List all campaigns with optional status filtering
    """
    initialize_sample_campaigns()

    with latency_tracker:
        campaigns = list(campaigns_db.values())

        if status_filter:
            try:
                filter_status = CampaignStatus(status_filter)
                campaigns = [c for c in campaigns if c.status == filter_status]
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid status filter: {status_filter}"
                )

        return campaigns


@router.post("/", response_model=Campaign)
async def create_campaign(
    campaign_data: CampaignCreate,
    latency_tracker: LatencyTracker = Depends(track_latency("create_campaign"))
):
    """
    Create a new campaign
    """
    with latency_tracker:
        campaign_id = f"camp_{uuid.uuid4().hex[:8]}"
        now = datetime.now()

        new_campaign = Campaign(
            id=campaign_id,
            name=campaign_data.name,
            status=CampaignStatus.ACTIVE,
            budget_config=campaign_data.budget_config,
            target_ctr=campaign_data.target_ctr,
            target_cvr=campaign_data.target_cvr,
            created_at=now,
            updated_at=now
        )

        campaigns_db[campaign_id] = new_campaign
        budget_tracking[campaign_id] = {
            "spent_today": 0.0,
            "hourly_spending": [0.0] * 24
        }

        logger.info(f"Created new campaign: {campaign_id}")
        return new_campaign


@router.get("/{campaign_id}", response_model=Campaign)
async def get_campaign(
    campaign_id: str,
    latency_tracker: LatencyTracker = Depends(track_latency("get_campaign"))
):
    """
    Get campaign details by ID
    """
    initialize_sample_campaigns()

    with latency_tracker:
        if campaign_id not in campaigns_db:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Campaign {campaign_id} not found"
            )

        return campaigns_db[campaign_id]


@router.put("/{campaign_id}", response_model=Campaign)
async def update_campaign(
    campaign_id: str,
    update_data: CampaignUpdate,
    latency_tracker: LatencyTracker = Depends(track_latency("update_campaign"))
):
    """
    Update campaign configuration
    """
    initialize_sample_campaigns()

    with latency_tracker:
        if campaign_id not in campaigns_db:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Campaign {campaign_id} not found"
            )

        campaign = campaigns_db[campaign_id]

        # Update fields if provided
        if update_data.name is not None:
            campaign.name = update_data.name
        if update_data.status is not None:
            campaign.status = update_data.status
        if update_data.budget_config is not None:
            campaign.budget_config = update_data.budget_config
        if update_data.target_ctr is not None:
            campaign.target_ctr = update_data.target_ctr
        if update_data.target_cvr is not None:
            campaign.target_cvr = update_data.target_cvr

        campaign.updated_at = datetime.now()

        logger.info(f"Updated campaign: {campaign_id}")
        return campaign


@router.delete("/{campaign_id}")
async def delete_campaign(
    campaign_id: str,
    latency_tracker: LatencyTracker = Depends(track_latency("delete_campaign"))
):
    """
    Delete a campaign
    """
    with latency_tracker:
        if campaign_id not in campaigns_db:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Campaign {campaign_id} not found"
            )

        del campaigns_db[campaign_id]
        if campaign_id in budget_tracking:
            del budget_tracking[campaign_id]

        logger.info(f"Deleted campaign: {campaign_id}")
        return {"status": "success", "message": f"Campaign {campaign_id} deleted"}


@router.get("/{campaign_id}/budget", response_model=BudgetStatus)
async def get_budget_status(
    campaign_id: str,
    latency_tracker: LatencyTracker = Depends(track_latency("get_budget_status"))
):
    """
    Get current budget status for a campaign
    """
    initialize_sample_campaigns()

    with latency_tracker:
        if campaign_id not in campaigns_db:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Campaign {campaign_id} not found"
            )

        campaign = campaigns_db[campaign_id]
        tracking = budget_tracking.get(campaign_id, {})

        spent_today = tracking.get("spent_today", 0.0)
        daily_limit = campaign.budget_config.daily_limit
        remaining = max(0, daily_limit - spent_today)
        pacing_ratio = spent_today / daily_limit if daily_limit > 0 else 0
        hourly_spending = tracking.get("hourly_spending", [0.0] * 24)

        return BudgetStatus(
            campaign_id=campaign_id,
            daily_limit=daily_limit,
            spent_today=spent_today,
            remaining=remaining,
            pacing_ratio=pacing_ratio,
            hourly_spending=hourly_spending,
            is_over_budget=spent_today > daily_limit
        )


@router.put("/{campaign_id}/budget")
async def update_budget(
    campaign_id: str,
    budget_config: BudgetConfig,
    latency_tracker: LatencyTracker = Depends(track_latency("update_budget"))
):
    """
    Update budget configuration for a campaign
    """
    initialize_sample_campaigns()

    with latency_tracker:
        if campaign_id not in campaigns_db:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Campaign {campaign_id} not found"
            )

        campaign = campaigns_db[campaign_id]
        campaign.budget_config = budget_config
        campaign.updated_at = datetime.now()

        logger.info(f"Updated budget for campaign: {campaign_id}")
        return {"status": "success", "message": "Budget configuration updated"}


@router.post("/{campaign_id}/spend")
async def record_spend(
    campaign_id: str,
    spend_data: Dict[str, float],
    latency_tracker: LatencyTracker = Depends(track_latency("record_spend"))
):
    """
    Record spending for a campaign (for simulation/testing)
    """
    initialize_sample_campaigns()

    with latency_tracker:
        if campaign_id not in campaigns_db:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Campaign {campaign_id} not found"
            )

        amount = spend_data.get("amount", 0.0)
        hour = spend_data.get("hour", datetime.now().hour)

        if campaign_id not in budget_tracking:
            budget_tracking[campaign_id] = {
                "spent_today": 0.0,
                "hourly_spending": [0.0] * 24
            }

        budget_tracking[campaign_id]["spent_today"] += amount
        if 0 <= hour < 24:
            budget_tracking[campaign_id]["hourly_spending"][hour] += amount

        logger.info(f"Recorded spend of {amount} for campaign {campaign_id}")
        return {"status": "success", "amount_recorded": amount}