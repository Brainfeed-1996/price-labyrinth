from fastapi import APIRouter, HTTPException, status, Depends, Body
from typing import List, Dict, Any
from pydantic import BaseModel
from app.models.base import ElasticityModel
from app.simulation.elasticity import ElasticityCalculator, build_elasticity_summary
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


class ElasticityTrainRequest(BaseModel):
    product_id: str
    prices: List[float]
    demands: List[float]
    model_type: str = "linear"


# In-memory store for elasticity models
_elasticity_models_store: dict[str, ElasticityModel] = {}

@router.post("/train", response_model=ElasticityModel)
async def train_elasticity_model(
    request: ElasticityTrainRequest = Body(...)
):
    """
    Train an elasticity model from historical data.
    Expects a JSON body with product_id, prices, and demands.
    """
    if not request.prices or len(request.prices) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least two data points are required for training"
        )
    if len(request.prices) != len(request.demands):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Prices and demands must have the same length"
        )

    # Train the model
    try:
        model = ElasticityCalculator.train_model(request.prices, request.demands)
        # Override the product_id with the provided one
        model.product_id = request.product_id
        model.model_type = request.model_type
        # Store the model
        _elasticity_models_store[model.id] = model
        logger.info(f"Trained elasticity model {model.id} for product {request.product_id}")
        return model
    except Exception as e:
        logger.error(f"Error training elasticity model: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to train elasticity model: {str(e)}"
        )

@router.get("/models", response_model=List[ElasticityModel])
async def list_elasticity_models():
    """List all elasticity models."""
    return list(_elasticity_models_store.values())

@router.get("/models/{model_id}", response_model=ElasticityModel)
async def get_elasticity_model(model_id: str):
    """Get a specific elasticity model by ID."""
    if model_id not in _elasticity_models_store:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Elasticity model {model_id} not found"
        )
    return _elasticity_models_store[model_id]

@router.delete("/models/{model_id}", status_code=status.HTTP_200_OK)
async def delete_elasticity_model(model_id: str):
    """
    Archive (soft delete) an elasticity model.
    In this implementation, we remove it from the store.
    """
    if model_id not in _elasticity_models_store:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Elasticity model {model_id} not found"
        )
    # Soft delete: we remove it from the store (archive by removal)
    del _elasticity_models_store[model_id]
    logger.info(f"Archived elasticity model {model_id}")
    return {"message": f"Elasticity model {model_id} archived"}