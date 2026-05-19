"""
Engine Service for Price Labyrinth
Bridges the rule engine and scenario engine for the FastAPI application.
"""
import asyncio
from typing import Dict, List, Optional, Any
from app.rules.rule_engine import RuleEngine, RuleEngineConfig, ProductInput
from app.rules.rule_loader import load_rules_from_dict, validate_rule_schema
from app.simulation.scenario_engine import ScenarioEngine
from app.simulation.elasticity import ElasticityCalculator
from app.models.base import (
    PricingRule,
    ElasticityModel,
    ScenarioInput,
    SimulationResult,
    ScenarioComparison,
)
from app.utils.logger import get_logger
import logging

logger = logging.getLogger(__name__)


class EngineService:
    """
    Central service that orchestrates rule loading, evaluation,
    and scenario simulation.
    """

    def __init__(self):
        self._ready = False
        self.rule_engine: Optional[RuleEngine] = None
        self.scenario_engine: Optional[ScenarioEngine] = None
        self.elasticity_models: Dict[str, ElasticityModel] = {}
        self.rules_store: Dict[str, PricingRule] = {}
        self.logger = logger

    async def initialize(self) -> None:
        """Initialize the engine service by loading default rules."""
        self.rule_engine = RuleEngine(RuleEngineConfig())
        await self._load_default_rules()
        self.scenario_engine = ScenarioEngine(self.rule_engine, self.elasticity_models)
        self._ready = True
        self.logger.info("Engine service initialized successfully")

    async def _load_default_rules(self) -> None:
        """Load a set of default pricing rules."""
        default_rules = {
            "rules": [
                {
                    "id": "default-volume-discount",
                    "name": "Default Volume Discount",
                    "description": "Apply a 5% discount for base prices above $100",
                    "conditions": [
                        {
                            "field": "base_price",
                            "operator": "gt",
                            "value": 100.0,
                            "logical_group": "default",
                        }
                    ],
                    "actions": [
                        {
                            "action_type": "apply_discount",
                            "value": 5.0,
                            "target_product_id": None,
                        }
                    ],
                    "priority": 1,
                    "enabled": True,
                    "scope": "global",
                    "version": 1,
                    "created_at": "2026-01-01T00:00:00Z",
                    "updated_at": "2026-01-01T00:00:00Z",
                },
                {
                    "id": "default-premium-margin",
                    "name": "Default Premium Margin",
                    "description": "Ensure 50% margin for electronics category",
                    "conditions": [
                        {
                            "field": "category",
                            "operator": "eq",
                            "value": "electronics",
                            "logical_group": "default",
                        }
                    ],
                    "actions": [
                        {
                            "action_type": "set_margin",
                            "value": 50.0,
                            "target_product_id": None,
                        }
                    ],
                    "priority": 2,
                    "enabled": True,
                    "scope": "category",
                    "version": 1,
                    "created_at": "2026-01-01T00:00:00Z",
                    "updated_at": "2026-01-01T00:00:00Z",
                },
            ]
        }
        try:
            rules = load_rules_from_dict(default_rules)
            self.rules_store = {rule.id: rule for rule in rules}
            self.rule_engine.load_rules(rules)
            self.logger.info(f"Loaded {len(rules)} default rules")
        except Exception as e:
            self.logger.warning(f"Failed to load default rules: {e}")

    def is_ready(self) -> bool:
        """Check if the engine service is ready."""
        return self._ready

    def add_rule(self, rule: PricingRule) -> None:
        """Add a pricing rule to the engine."""
        self.rules_store[rule.id] = rule
        all_rules = list(self.rules_store.values())
        self.rule_engine.load_rules(all_rules)
        self.logger.info(f"Added rule {rule.id}")

    def update_rule(self, rule: PricingRule) -> None:
        """Update an existing pricing rule."""
        self.rules_store[rule.id] = rule
        all_rules = list(self.rules_store.values())
        self.rule_engine.load_rules(all_rules)
        self.logger.info(f"Updated rule {rule.id}")

    def delete_rule(self, rule_id: str) -> None:
        """Soft-delete a rule by ID."""
        if rule_id in self.rules_store:
            rule = self.rules_store[rule_id]
            rule.name = f"{rule.name} [deleted]"
            self.logger.info(f"Soft deleted rule {rule_id}")

    def get_all_rules(self) -> List[PricingRule]:
        """Get all rules."""
        return list(self.rules_store.values())

    def get_active_rules(self) -> List[PricingRule]:
        """Get only enabled rules."""
        return [r for r in self.rules_store.values() if r.enabled]

    def get_rule(self, rule_id: str) -> Optional[PricingRule]:
        """Get a specific rule by ID."""
        return self.rules_store.get(rule_id)

    def set_rule_enabled(self, rule_id: str, enabled: bool) -> bool:
        """Enable or disable a rule."""
        if rule_id not in self.rules_store:
            return False
        self.rules_store[rule_id].enabled = enabled
        all_rules = list(self.rules_store.values())
        self.rule_engine.load_rules(all_rules)
        return True

    def evaluate_products(
        self, products: List[ProductInput]
    ) -> tuple:
        """Evaluate rules against a list of products."""
        products_dict = {p.id: p for p in products}
        return self.rule_engine.evaluate(products_dict, {})

    def run_scenario(
        self, scenario: ScenarioInput, products: List[ProductInput]
    ) -> SimulationResult:
        """Run a single pricing scenario."""
        products_dict = {p.id: p for p in products}
        return self.scenario_engine.run_scenario(scenario, products_dict)

    def compare_scenarios(
        self, scenarios: List[ScenarioInput], products: List[ProductInput]
    ) -> ScenarioComparison:
        """Compare multiple scenarios."""
        return self.scenario_engine.compare_scenarios(scenarios, products)

    def train_elasticity_model(
        self, product_id: str, prices: List[float], demands: List[float]
    ) -> ElasticityModel:
        """Train an elasticity model from historical data."""
        model = ElasticityCalculator.train_model(prices, demands)
        model.product_id = product_id
        self.elasticity_models[model.id] = model
        return model

    def get_elasticity_model(self, model_id: str) -> Optional[ElasticityModel]:
        """Get a specific elasticity model."""
        return self.elasticity_models.get(model_id)

    def list_elasticity_models(self) -> List[ElasticityModel]:
        """List all elasticity models."""
        return list(self.elasticity_models.values())
