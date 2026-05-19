from fastapi import APIRouter, HTTPException, status, Request, Query, Response
from typing import List, Optional, Dict, Any
import orjson
from app.models.base import ScenarioComparison, SimulationResult
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

router = APIRouter()

# In-memory store for comparisons
_comparisons_store: dict[str, ScenarioComparison] = {}

@router.post("", response_model=ScenarioComparison, status_code=status.HTTP_201_CREATED)
async def create_comparison(
    comparison: ScenarioComparison,
    request: Request
):
    """
    Create a named comparison.
    The comparison object should have an id, comparison_name, scenarios, winner_id, recommendation, and created_at.
    If the id already exists, we will overwrite it? The requirement doesn't specify, but we'll treat as create or update.
    However, the requirement says: "POST /api/comparisons - create a named comparison"
    We'll generate an id if not provided? But the model requires an id. Let's assume the client provides the id.
    If the id already exists, we return the existing one (idempotent) or update? We'll do update for simplicity.
    """
    # If the client didn't provide an id, we generate one (but the model requires it, so we assume it's provided)
    # We'll just store it.
    _comparisons_store[comparison.id] = comparison
    logger.info(f"Created/updated comparison {comparison.id}")
    return comparison

@router.get("", response_model=List[ScenarioComparison])
async def list_comparisons():
    """
    List all comparisons.
    """
    return list(_comparisons_store.values())

@router.get("/{comparison_id}", response_model=ScenarioComparison)
async def get_comparison(
    comparison_id: str,
    search: Optional[str] = Query(None, description="Text search in scenario IDs")
):
    """
    Get a comparison by id.
    Supports text search of scenario IDs and relevance sorting (we'll do a simple filter and sort by relevance).
    """
    if comparison_id not in _comparisons_store:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Comparison {comparison_id} not found")
    
    comparison = _comparisons_store[comparison_id]
    
    # If search parameter is provided, filter scenarios by scenario_id (case-insensitive) and sort by relevance
    if search:
        search_lower = search.lower()
        filtered_scenarios = [
            scenario for scenario in comparison.scenarios 
            if search_lower in scenario.scenario_id.lower()
        ]
        # Sort by relevance: exact match first, then contains
        filtered_scenarios.sort(key=lambda s: (
            0 if s.scenario_id.lower() == search_lower else 1,
            s.scenario_id.lower()
        ))
        # Create a new comparison object with filtered scenarios
        # We'll create a copy of the comparison with filtered scenarios
        comparison = comparison.model_copy(update={"scenarios": filtered_scenarios})
    
    return comparison

@router.delete("/{comparison_id}", status_code=status.HTTP_200_OK)
async def delete_comparison(comparison_id: str):
    """
    Delete a comparison by id.
    """
    if comparison_id not in _comparisons_store:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Comparison {comparison_id} not found")
    
    del _comparisons_store[comparison_id]
    logger.info(f"Deleted comparison {comparison_id}")
    return {"message": f"Comparison {comparison_id} deleted"}

@router.get("/history/recent", response_model=List[ScenarioComparison])
async def get_recent_comparisons(limit: int = Query(10, ge=1, le=100)):
    """
    Get the last 10 comparisons sorted by createdAt descending.
    """
    comparisons = list(_comparisons_store.values())
    # Sort by created_at descending
    comparisons.sort(key=lambda c: c.created_at, reverse=True)
    return comparisons[:limit]

@router.get("/{comparison_id}/export")
async def export_comparison(comparison_id: str):
    """
    Export a comparison as JSON.
    Returns the comparison as JSON with media type application/json.
    """
    if comparison_id not in _comparisons_store:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Comparison {comparison_id} not found")
    
    comparison = _comparisons_store[comparison_id]
    # Use orjson for fast JSON serialization
    content = orjson.dumps(comparison.model_dump())
    return Response(content=content, media_type="application/json")