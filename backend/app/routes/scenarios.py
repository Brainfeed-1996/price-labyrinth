from fastapi import APIRouter, HTTPException, status, Depends, Request
from typing import List, Dict, Any
from app.models.base import ScenarioInput, SimulationResult, ScenarioComparison
from app.rules.rule_engine import ProductInput
from app.simulation.scenario_engine import ScenarioEngine
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

# Dependency to get the scenario engine from app state
def get_scenario_engine(request: Request) -> ScenarioEngine:
    engine_service = getattr(request.app.state, 'engine_service', None)
    if engine_service is None:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Engine service not available")
    return engine_service.scenario_engine


@router.post("/run", response_model=SimulationResult)
async def run_scenario(
    scenario: ScenarioInput,
    products: List[Dict[str, Any]],
    engine: ScenarioEngine = Depends(get_scenario_engine)
):
    """
    Run a single scenario.
    Takes a ScenarioInput and a list of product dicts, runs through the scenario engine,
    and returns a SimulationResult.
    """
    product_inputs = [ProductInput(**p) for p in products]
    products_dict = {p['id']: product_inputs[i] for i, p in enumerate(products)}
    try:
        result = engine.run_scenario(scenario, products_dict)
        logger.info(f"Ran scenario {scenario.id} with revenue lift {result.revenue_lift_pct:.2f}%")
        return result
    except Exception as e:
        logger.error(f"Error running scenario {scenario.id}: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.post("/compare", response_model=ScenarioComparison)
async def compare_scenarios(
    data: Dict[str, Any],
    engine: ScenarioEngine = Depends(get_scenario_engine)
):
    """
    Compare multiple scenarios in a single request.
    Body: { scenarios: [...], products: [...] }
    Returns a ScenarioComparison with a winner recommendation.
    """
    scenarios_data = data.get("scenarios", [])
    products_data = data.get("products", [])

    scenarios = [ScenarioInput(**s) for s in scenarios_data]
    product_inputs = [ProductInput(**p) for p in products_data]
    products_dict = {p['id']: product_inputs[i] for i, p in enumerate(products_data)}

    try:
        comparison = engine.compare_scenarios(scenarios, products_dict)
        logger.info(f"Compared {len(scenarios)} scenarios, winner: {comparison.winner_id}")
        return comparison
    except Exception as e:
        logger.error(f"Error comparing scenarios: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))
