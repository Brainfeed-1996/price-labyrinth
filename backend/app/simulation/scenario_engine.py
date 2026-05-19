from typing import Dict, List, Tuple, Any, Optional
import time
import math
from app.models.base import (
    ScenarioInput,
    SimulationResult,
    ScenarioComparison,
    ElasticityModel,
    PricingRule,
)
from app.models.enums import Operator, ActionType
from app.rules.rule_engine import RuleEngine, ProductInput, ProductOutput
from app.simulation.elasticity import ElasticityCalculator
import logging

logger = logging.getLogger(__name__)


class ScenarioEngine:
    def __init__(self, rule_engine: RuleEngine, elasticity_models: Dict[str, ElasticityModel]):
        self.rule_engine = rule_engine
        self.elasticity_models = elasticity_models

    def run_scenario(self, scenario: ScenarioInput, products: Dict[str, ProductInput]) -> SimulationResult:
        """
        Run a single scenario.
        Steps:
        1. Apply price overrides from scenario (if any) to products.
        2. Apply rule engine to get base product outputs (without elasticity).
        3. Apply elasticity model if provided and adjust demand units.
        4. Calculate revenue and other metrics.
        5. Generate explanation and confidence score.
        6. Measure latency.
        """
        start_time = time.perf_counter()

        # Make a copy of products to avoid modifying the original
        # We'll create a new dict of ProductInput with potential price overrides
        products_for_scenario: Dict[str, ProductInput] = {}
        for product_id, product_input in products.items():
            # Create a copy of the product input
            product_copy = ProductInput(
                id=product_input.id,
                name=product_input.name,
                category=product_input.category,
                cost=product_input.cost,
                base_price=product_input.base_price,
                demand_units=product_input.demand_units,
                metadata=product_input.metadata.copy(),
            )
            # Apply price overrides if present
            if product_id in scenario.price_overrides:
                product_copy.base_price = scenario.price_overrides[product_id]
            products_for_scenario[product_id] = product_copy

        # Run the rule engine to get base product outputs (without elasticity adjustments)
        base_product_outputs, rule_explanations = self.rule_engine.evaluate(
            products_for_scenario, {}
        )

        # Apply elasticity model if provided
        elasticity_applied = False
        elasticity_model = None
        if scenario.elasticity_model_id and scenario.elasticity_model_id in self.elasticity_models:
            elasticity_model = self.elasticity_models[scenario.elasticity_model_id]
            elasticity_applied = True
            # Adjust demand units based on elasticity
            for product_id, product_output in base_product_outputs.items():
                if product_id == elasticity_model.product_id:
                    # Calculate price change percentage from base price (original base price of the product)
                    # Note: We don't have the original base price stored in product_output, but we have it in the product input
                    original_base_price = products[product_id].base_price
                    if original_base_price != 0:
                        price_change_pct = ((product_output.final_price - original_base_price) / original_base_price) * 100
                    else:
                        price_change_pct = 0.0
                    # Predict demand change
                    demand_change_pct = ElasticityCalculator.predict_demand_change(
                        elasticity_model.price_elasticity, price_change_pct
                    )
                    # Adjust demand units
                    base_product_outputs[product_id].demand_units *= (1 + demand_change_pct / 100)
                    # Also update the expected revenue later when we recalculate

        # Recalculate expected revenue and other derived fields after elasticity adjustment
        for product_output in base_product_outputs.values():
            # Recalculate margin and expected revenue
            product_output.margin = product_output.final_price - product_output.cost
            if product_output.final_price != 0:
                product_output.margin_pct = (product_output.margin / product_output.final_price) * 100
            else:
                product_output.margin_pct = 0.0
            product_output.expected_revenue = product_output.final_price * product_output.demand_units

        # Calculate scenario-level metrics
        base_revenue = sum(p.base_price * p.demand_units for p in products.values())
        generated_revenue = sum(po.expected_revenue for po in base_product_outputs.values())
        revenue_lift_pct = 0.0
        if base_revenue != 0:
            revenue_lift_pct = ((generated_revenue - base_revenue) / base_revenue) * 100

        total_simulated_units = sum(po.demand_units for po in base_product_outputs.values())
        # Average price per unit weighted by demand
        if total_simulated_units != 0:
            price_per_unit_avg = sum(po.final_price * po.demand_units for po in base_product_outputs.values()) / total_simulated_units
        else:
            price_per_unit_avg = 0.0

        # Confidence score: based on elasticity model's r2_score and training data points
        confidence_score = 0.0
        if elasticity_model:
            # Confidence = min(1.0, sqrt(training_data_points / 1000)) * r2_score
            data_factor = min(1.0, math.sqrt(elasticity_model.training_data_points / 1000))
            confidence_score = data_factor * elasticity_model.r2_score
        else:
            # If no elasticity model, confidence is based on rule application only (we can set a default or leave 0)
            confidence_score = 0.5  # Default confidence when no elasticity model

        # Measure latency
        latency_ms = (time.perf_counter() - start_time) * 1000

        # Build explanation list
        explanation = []
        explanation.extend(rule_explanations)
        if elasticity_applied and elasticity_model:
            explanation.append({
                "type": "elasticity_application",
                "model_id": elasticity_model.id,
                "product_id": elasticity_model.product_id,
                "price_elasticity": elasticity_model.price_elasticity,
                "base_revenue": base_revenue,
                "generated_revenue": generated_revenue,
            })

        return SimulationResult(
            scenario_id=scenario.id,
            generated_revenue=generated_revenue,
            base_revenue=base_revenue,
            revenue_lift_pct=revenue_lift_pct,
            simulated_units=total_simulated_units,
            price_per_unit_avg=price_per_unit_avg,
            elasticity_applied=elasticity_applied,
            rules_applied=list(set([rule_id for po in base_product_outputs.values() for rule_id in po.rules_applied])),
            explanation=explanation,
            confidence_score=confidence_score,
            latency_ms=latency_ms,
        )

    def compare_scenarios(self, scenarios: List[ScenarioInput], products: List[ProductInput]) -> ScenarioComparison:
        """
        Compare multiple scenarios.
        Steps:
        1. Convert products list to dict for easier lookup.
        2. Run each scenario.
        3. Determine the winner (highest revenue_lift_pct).
        4. Generate a recommendation.
        5. Return a ScenarioComparison object.
        """
        products_dict = {p.id: p for p in products}
        scenario_results = []
        for scenario in scenarios:
            result = self.run_scenario(scenario, products_dict)
            scenario_results.append(result)

        # Determine winner: scenario with highest revenue_lift_pct
        winner_id = None
        if scenario_results:
            winner = max(scenario_results, key=lambda r: r.revenue_lift_pct)
            winner_id = winner.scenario_id

        # Generate recommendation
        recommendation = self._generate_recommendation(scenario_results, winner_id)

        comparison = ScenarioComparison(
            id=f"comp_{int(time.time())}",
            comparison_name=f"Comparison of {len(scenarios)} scenarios",
            scenarios=scenario_results,
            winner_id=winner_id,
            recommendation=recommendation,
            created_at=datetime.now(),
        )
        return comparison

    def run_batch_scenarios(self, scenarios: List[ScenarioInput], products: Dict[str, ProductInput]) -> List[SimulationResult]:
        """
        Run multiple scenarios in batch.
        """
        return [self.run_scenario(scenario, products) for scenario in scenarios]

    def _generate_recommendation(self, scenario_results: List[SimulationResult], winner_id: str | None) -> str:
        """
        Generate a recommendation string based on the scenario results.
        """
        if not scenario_results:
            return "No scenarios to compare."

        if winner_id is None:
            return "No winner could be determined."

        winner = next((r for r in scenario_results if r.scenario_id == winner_id), None)
        if winner is None:
            return "Winner not found in results."

        # Simple recommendation based on revenue lift
        if winner.revenue_lift_pct > 0:
            return (
                f"Scenario '{winner.scenario_id}' is recommended with a revenue lift of {winner.revenue_lift_pct:.2f}%. "
                f"It applies {len(winner.rules_applied)} rules and {'does' if winner.elasticity_applied else 'does not'} "
                f"apply elasticity modeling."
            )
        else:
            return (
                f"No scenario shows a positive revenue lift. The best scenario is '{winner.scenario_id}' "
                f"with a revenue change of {winner.revenue_lift_pct:.2f}%. Consider adjusting rules or elasticity assumptions."
            )