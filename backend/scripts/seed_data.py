"""Seed script for Price Labyrinth backend.

Populates the in-memory stores with sample pricing rules, elasticity models,
and comparison scenarios so the application has usable data on startup.
"""
import asyncio
import logging
from app.main import app
from app.models.base import (
    PricingRule,
    PricingRuleCondition,
    PricingRuleAction,
    ElasticityModel,
    ScenarioInput,
    ScenarioComparison,
    SimulationResult
)
from app.models.enums import Operator, ActionType
from app.services.engine_service import engine_service

logger = logging.getLogger(__name__)


def create_sample_rules() -> list[PricingRule]:
    rules = [
        PricingRule(
            id="volume-discount-tier1",
            name="Volume Discount – Economy Tier",
            description="5% discount for products with base price > $50",
            conditions=[
                PricingRuleCondition(
                    field="base_price",
                    operator=Operator.GT,
                    value=50.0,
                    logical_group="default",
                )
            ],
            actions=[
                PricingRuleAction(
                    action_type=ActionType.APPLY_DISCOUNT,
                    value=5.0,
                )
            ],
            priority=1,
            enabled=True,
            scope="global",
            version=1,
            created_at=now_utc(),
            updated_at=now_utc(),
        ),
        PricingRule(
            id="premium-electronics-margin",
            name="Premium Electronics Minimum Margin",
            description="Ensure at least 40% gross margin on all electronics items",
            conditions=[
                PricingRuleCondition(
                    field="category",
                    operator=Operator.CONTAINS,
                    value="electronics",
                    logical_group="default",
                )
            ],
            actions=[
                PricingRuleAction(
                    action_type=ActionType.SET_MARGIN,
                    value=40.0,
                )
            ],
            priority=2,
            enabled=True,
            scope="category",
            version=1,
            created_at=now_utc(),
            updated_at=now_utc(),
        ),
        PricingRule(
            id="clearance-fire-sale",
            name="Clearance – Fire Sale",
            description="30% markdown for inventory exceeding 500 units",
            conditions=[
                PricingRuleCondition(
                    field="demand_units",
                    operator=Operator.GT,
                    value=500.0,
                    logical_group="default",
                )
            ],
            actions=[
                PricingRuleAction(
                    action_type=ActionType.APPLY_DISCOUNT,
                    value=30.0,
                )
            ],
            priority=10,
            enabled=False,
            scope="global",
            version=1,
            created_at=now_utc(),
            updated_at=now_utc(),
        ),
        PricingRule(
            id="q4-holiday-premium",
            name="Q4 Holiday Season Premium",
            description="Apply a 15% markup during the holiday season for top-tier items (base price > $200)",
            conditions=[
                PricingRuleCondition(
                    field="base_price",
                    operator=Operator.GT,
                    value=200.0,
                    logical_group="holiday",
                ),
                PricingRuleCondition(
                    field="base_price",
                    operator=Operator.LT,
                    value=500.0,
                    logical_group="holiday",
                ),
            ],
            actions=[
                PricingRuleAction(
                    action_type=ActionType.MULTIPLY,
                    value=1.15,
                )
            ],
            priority=5,
            enabled=True,
            scope="global",
            version=1,
            created_at=now_utc(),
            updated_at=now_utc(),
        ),
    ]
    return rules


def create_sample_elasticity_models() -> list[ElasticityModel]:
    base_ts = now_utc()
    return [
        ElasticityModel(
            id="elast-elec-001",
            product_id="electronics-001",
            price_elasticity=-1.54,
            intercept=5.25,
            r2_score=0.88,
            training_data_points=500,
            last_trained=base_ts,
            model_type="linear",
        ),
        ElasticityModel(
            id="elast-apparel-001",
            product_id="apparel-001",
            price_elasticity=-0.35,
            intercept=6.10,
            r2_score=0.72,
            training_data_points=300,
            last_trained=base_ts,
            model_type="linear",
        ),
        ElasticityModel(
            id="elast-groceries-001",
            product_id="groceries-001",
            price_elasticity=-0.12,
            intercept=7.80,
            r2_score=0.91,
            training_data_points=1000,
            last_trained=base_ts,
            model_type="linear",
        ),
        ElasticityModel(
            id="elast-luxury-001",
            product_id="luxury-001",
            price_elasticity=-2.30,
            intercept=4.50,
            r2_score=0.82,
            training_data_points=250,
            last_trained=base_ts,
            model_type="linear",
        ),
        ElasticityModel(
            id="elast-consumables-001",
            product_id="consumables-001",
            price_elasticity=-0.65,
            intercept=5.90,
            r2_score=0.78,
            training_data_points=600,
            last_trained=base_ts,
            model_type="linear",
        ),
    ]


def create_sample_scenario_comparisons() -> list[ScenarioComparison]:
    base_ts = now_utc()
    now_int = int(base_ts.timestamp())

    def mk_result(scen_id: str, lift: float) -> SimulationResult:
        return SimulationResult(
            scenario_id=scen_id,
            generated_revenue=110_000.0 + lift * 1_000,
            base_revenue=100_000.0,
            revenue_lift_pct=lift,
            simulated_units=1_500.0,
            price_per_unit_avg=73.33 + lift,
            elasticity_applied=True,
            rules_applied=["volume-discount-tier1"],
            explanation=[],
            confidence_score=0.82,
            latency_ms=1.2,
        )

    comp1 = ScenarioComparison(
        id=f"comp-base-{now_int}",
        comparison_name="Holiday Season vs Baseline",
        scenarios=[
            mk_result("baseline-no-rule", 0.0),
            mk_result("volume-discount-tier1", 8.5),
            mk_result("q4-holiday-premium", 12.3),
        ],
        winner_id="q4-holiday-premium",
        recommendation=(
            "The Q4 Holiday Premium scenario delivers the best revenue lift at 12.3%. "
            "Recommend enabling this rule with a priority of 5 for the holiday season window."
        ),
        created_at=base_ts,
    )

    comp2 = ScenarioComparison(
        id=f"comp-clearance-{now_int}",
        comparison_name="Clearance Fire Sale Evaluation",
        scenarios=[
            mk_result("no-clearance", 0.0),
            mk_result("clearance-fire-sale", -15.2),
        ],
        winner_id="no-clearance",
        recommendation=(
            "Activating the clearance-fire-sale rule decreases revenue by 15.2%. "
            "Do not enable this rule without additional demand elasticity modeling."
        ),
        created_at=base_ts,
    )

    return [comp1, comp2]


def now_utc():
    from datetime import datetime, timezone
    return datetime.now(timezone.utc)


async def seed() -> None:
    """Populate in-memory stores with seed data."""
    logger.info("Starting database seed...")

    # Seed rules
    rules = create_sample_rules()
    for rule in rules:
        engine_service.add_rule(rule)
    logger.info(f"Seeded {len(rules)} pricing rules")

    # Seed elasticity models
    models = create_sample_elasticity_models()
    for model in models:
        engine_service.elasticity_models[model.id] = model
    logger.info(f"Seeded {len(models)} elasticity models")

    logger.info("Seed complete.")


if __name__ == "__main__":
    import uvicorn

    logging.basicConfig(level=logging.INFO)
    logger.info("Running Price Labyrinth seed script...")

    # Run seeding inside an event loop
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(seed())

    logger.info("Seed complete. Shutting down.")
