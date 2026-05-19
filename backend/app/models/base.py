from enum import Enum
from typing import Any
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict, model_validator

# Import enums
from app.models.enums import Operator, ActionType


class PricingRuleCondition(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        str_min_length=1,
        validate_assignment=True,
    )
    field: str
    operator: Operator
    value: Any
    logical_group: str = Field(default="default")


class PricingRuleAction(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        str_min_length=1,
        validate_assignment=True,
    )
    action_type: ActionType
    value: float | str
    target_product_id: str | None = None


class PricingRule(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        str_min_length=1,
        validate_assignment=True,
    )
    id: str
    name: str
    description: str | None = None
    conditions: list[PricingRuleCondition]
    actions: list[PricingRuleAction]
    priority: int = 0
    enabled: bool = True
    scope: str = "global"
    created_at: datetime
    updated_at: datetime
    version: int = 1

    @model_validator(mode='after')
    def validate_rule_constraints(self):
        if not self.conditions:
            raise ValueError("Rule must have at least one condition")
        if not self.actions:
            raise ValueError("Rule must have at least one action")
        return self


class ElasticityModel(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        str_min_length=1,
        validate_assignment=True,
    )
    id: str
    product_id: str
    price_elasticity: float
    intercept: float = 0.0
    r2_score: float = 0.0
    training_data_points: int = 0
    last_trained: datetime
    model_type: str = "linear"


class ScenarioInput(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        str_min_length=1,
        validate_assignment=True,
    )
    id: str
    name: str
    description: str
    rules_to_apply: list[str] = []
    price_overrides: dict[str, float] = {}
    elasticity_model_id: str | None = None
    scenario_metadata: dict = {}


class SimulationResult(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        str_min_length=1,
        validate_assignment=True,
    )
    scenario_id: str
    generated_revenue: float
    base_revenue: float
    revenue_lift_pct: float
    simulated_units: float
    price_per_unit_avg: float
    elasticity_applied: bool
    rules_applied: list[str]
    explanation: list[dict]
    confidence_score: float
    latency_ms: float


class ScenarioComparison(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        str_min_length=1,
        validate_assignment=True,
    )
    id: str
    comparison_name: str
    scenarios: list[SimulationResult]
    winner_id: str | None = None
    recommendation: str
    created_at: datetime


class RuleAuditEntry(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        str_min_length=1,
        validate_assignment=True,
    )
    id: str
    rule_id: str
    action: str
    actor: str
    timestamp: datetime
    changes: dict
    previous_version: int