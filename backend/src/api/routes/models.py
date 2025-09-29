from fastapi import APIRouter, HTTPException, status, Depends, BackgroundTasks
from typing import List, Dict, Any
from datetime import datetime
import uuid
import asyncio

from src.api.models import (
    ModelInfo, ModelType, TrainingRequest, TrainingStatus,
    TrainingStatus as TrainingStatusEnum
)
from src.api.dependencies import (
    get_model_server, track_latency, LatencyTracker
)
from src.serving.model_server import ModelServer
from src.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/v1/models", tags=["models"])

# In-memory storage for training jobs (use proper database in production)
training_jobs: Dict[str, TrainingStatus] = {}


@router.get("/", response_model=List[ModelInfo])
async def list_models(
    model_server: ModelServer = Depends(get_model_server),
    latency_tracker: LatencyTracker = Depends(track_latency("list_models"))
):
    """
    List all available models and their information
    """
    with latency_tracker:
        models = []
        model_dict = model_server.get_all()

        # Get CTR model info
        if "ctr" in model_dict:
            models.append(ModelInfo(
                model_type=ModelType.CTR,
                version="1.0.0",
                status=TrainingStatusEnum.COMPLETED,
                performance_metrics={"auc": 0.75, "logloss": 0.45},
                trained_at=datetime.now(),
                deployed_at=datetime.now()
            ))

        # Get CVR model info
        if "cvr" in model_dict:
            models.append(ModelInfo(
                model_type=ModelType.CVR,
                version="1.0.0",
                status=TrainingStatusEnum.COMPLETED,
                performance_metrics={"auc": 0.68, "logloss": 0.52},
                trained_at=datetime.now(),
                deployed_at=datetime.now()
            ))

        # Get RL model info
        if "rl" in model_dict:
            models.append(ModelInfo(
                model_type=ModelType.RL,
                version="1.0.0",
                status=TrainingStatusEnum.COMPLETED,
                performance_metrics={"avg_reward": 125.5, "win_rate": 0.42},
                trained_at=datetime.now(),
                deployed_at=datetime.now()
            ))

        # Get Bandit model info
        if "bandit" in model_dict:
            models.append(ModelInfo(
                model_type=ModelType.BANDIT,
                version="1.0.0",
                status=TrainingStatusEnum.COMPLETED,
                performance_metrics={"regret": 0.15, "exploration_rate": 0.1},
                trained_at=datetime.now(),
                deployed_at=datetime.now()
            ))

        return models


@router.post("/train")
async def start_training(
    request: TrainingRequest,
    background_tasks: BackgroundTasks,
    latency_tracker: LatencyTracker = Depends(track_latency("start_training"))
):
    """
    Start training a new model
    """
    with latency_tracker:
        job_id = f"job_{uuid.uuid4().hex[:8]}"

        training_job = TrainingStatus(
            job_id=job_id,
            model_type=request.model_type,
            status=TrainingStatusEnum.PENDING,
            progress=0.0,
            started_at=datetime.now()
        )

        training_jobs[job_id] = training_job

        # Start training in background
        background_tasks.add_task(simulate_training, job_id, request)

        logger.info(f"Started training job {job_id} for model type {request.model_type}")
        return {"job_id": job_id, "status": "training_started"}


@router.get("/{model_type}/status")
async def get_model_status(
    model_type: ModelType,
    model_server: ModelServer = Depends(get_model_server),
    latency_tracker: LatencyTracker = Depends(track_latency("get_model_status"))
):
    """
    Get the current status of a specific model type
    """
    with latency_tracker:
        model_dict = model_server.get_all()

        if model_type.value not in model_dict:
            return {
                "model_type": model_type,
                "status": "not_deployed",
                "available": False
            }

        return {
            "model_type": model_type,
            "status": "deployed",
            "available": True,
            "last_updated": datetime.now().isoformat()
        }


@router.post("/{model_type}/deploy")
async def deploy_model(
    model_type: ModelType,
    deploy_config: Dict[str, Any],
    model_server: ModelServer = Depends(get_model_server),
    latency_tracker: LatencyTracker = Depends(track_latency("deploy_model"))
):
    """
    Deploy a trained model to production
    """
    with latency_tracker:
        try:
            # In a real implementation, this would load the model from checkpoint
            checkpoint_path = deploy_config.get("checkpoint_path")
            if not checkpoint_path:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="checkpoint_path is required"
                )

            # Simulate model deployment
            logger.info(f"Deploying {model_type} model from {checkpoint_path}")

            return {
                "status": "success",
                "model_type": model_type,
                "deployed_at": datetime.now().isoformat(),
                "message": f"{model_type} model deployed successfully"
            }

        except Exception as e:
            logger.error(f"Failed to deploy {model_type} model: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Model deployment failed: {str(e)}"
            )


@router.get("/training/{job_id}")
async def get_training_status(
    job_id: str,
    latency_tracker: LatencyTracker = Depends(track_latency("get_training_status"))
):
    """
    Get the status of a training job
    """
    with latency_tracker:
        if job_id not in training_jobs:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Training job {job_id} not found"
            )

        return training_jobs[job_id]


@router.delete("/training/{job_id}")
async def cancel_training(
    job_id: str,
    latency_tracker: LatencyTracker = Depends(track_latency("cancel_training"))
):
    """
    Cancel a running training job
    """
    with latency_tracker:
        if job_id not in training_jobs:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Training job {job_id} not found"
            )

        job = training_jobs[job_id]
        if job.status not in [TrainingStatusEnum.RUNNING, TrainingStatusEnum.PENDING]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot cancel job in status: {job.status}"
            )

        job.status = TrainingStatusEnum.FAILED
        logger.info(f"Cancelled training job {job_id}")

        return {"status": "cancelled", "job_id": job_id}


@router.get("/metrics")
async def get_model_metrics(
    model_type: str = None,
    model_server: ModelServer = Depends(get_model_server),
    latency_tracker: LatencyTracker = Depends(track_latency("get_model_metrics"))
):
    """
    Get performance metrics for deployed models
    """
    with latency_tracker:
        metrics = {}

        # Sample metrics for demonstration
        all_metrics = {
            "ctr": {
                "auc": 0.752,
                "logloss": 0.445,
                "precision": 0.68,
                "recall": 0.72,
                "f1_score": 0.70,
                "last_evaluated": datetime.now().isoformat()
            },
            "cvr": {
                "auc": 0.684,
                "logloss": 0.521,
                "precision": 0.45,
                "recall": 0.52,
                "f1_score": 0.48,
                "last_evaluated": datetime.now().isoformat()
            },
            "rl": {
                "avg_reward": 125.5,
                "win_rate": 0.42,
                "avg_bid": 3.2,
                "total_episodes": 50000,
                "convergence_episode": 35000,
                "last_evaluated": datetime.now().isoformat()
            },
            "bandit": {
                "cumulative_regret": 0.15,
                "exploration_rate": 0.1,
                "avg_reward": 98.3,
                "confidence_bound": 0.05,
                "last_evaluated": datetime.now().isoformat()
            }
        }

        if model_type:
            if model_type in all_metrics:
                metrics[model_type] = all_metrics[model_type]
        else:
            model_dict = model_server.get_all()
            for mt in model_dict.keys():
                if mt in all_metrics:
                    metrics[mt] = all_metrics[mt]

        return metrics


async def simulate_training(job_id: str, request: TrainingRequest):
    """
    Simulate model training process (background task)
    """
    try:
        job = training_jobs[job_id]
        job.status = TrainingStatusEnum.RUNNING

        # Simulate training progress
        for progress in range(0, 101, 10):
            await asyncio.sleep(1)  # Simulate training time
            job.progress = progress / 100.0

            if progress == 50:
                job.metrics = {"loss": 0.5, "accuracy": 0.7}
            elif progress == 100:
                job.metrics = {"loss": 0.3, "accuracy": 0.85}

        job.status = TrainingStatusEnum.COMPLETED
        logger.info(f"Training job {job_id} completed successfully")

    except Exception as e:
        job.status = TrainingStatusEnum.FAILED
        logger.error(f"Training job {job_id} failed: {e}")