from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Any, Optional
import logging
from app.models.base import PricingRule, PricingRuleCondition, PricingRuleAction
from app.models.enums import Operator, ActionType

logger = logging.getLogger(__name__)


@dataclass
class RuleEngineConfig:
    tolerance: float = 0.001
    max_iterations: int = 100


@dataclass
class ProductInput:
    id: str
    name: str
    category: str
    cost: float
    base_price: float
    demand_units: float
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ProductOutput:
    id: str
    name: str
    category: str
    base_price: float
    final_price: float
    price_change_pct: float
    cost: float
    margin: float
    margin_pct: float
    demand_units: float
    expected_revenue: float
    rules_applied: List[str] = field(default_factory=list)


class RuleEngine:
    def __init__(self, config: RuleEngineConfig):
        self.config = config
        self.rules: List[PricingRule] = []
        self._rule_map: Dict[str, PricingRule] = {}

    def load_rules(self, rules: List[PricingRule]) -> None:
        """Load rules into the engine, validating no duplicate IDs."""
        seen_ids = set()
        for rule in rules:
            if rule.id in seen_ids:
                raise ValueError(f"Duplicate rule ID: {rule.id}")
            seen_ids.add(rule.id)
        self.rules = rules
        self._rule_map = {rule.id: rule for rule in rules}
        logger.info(f"Loaded {len(rules)} rules into the rule engine")

    def evaluate(
        self, products: Dict[str, ProductInput], context: Dict[str, Any]
    ) -> Tuple[Dict[str, ProductOutput], List[Dict]]:
        """
        Evaluate all products against the loaded rules.
        Returns a tuple of (products_output, explanations).
        """
        # Sort rules by priority (higher first), then by scope specificity (product -> category -> global)
        sorted_rules = sorted(
            self.rules,
            key=lambda r: (
                -r.priority,  # Higher priority first
                0 if r.scope == "product" else 1 if r.scope == "category" else 2,  # Specificity
                r.id,  # Tie-breaker by ID for deterministic ordering
            ),
        )

        # Initialize product outputs with base values
        product_outputs: Dict[str, ProductOutput] = {}
        for product_id, product_input in products.items():
            product_outputs[product_id] = ProductOutput(
                id=product_input.id,
                name=product_input.name,
                category=product_input.category,
                base_price=product_input.base_price,
                final_price=product_input.base_price,  # Start with base price
                price_change_pct=0.0,
                cost=product_input.cost,
                margin=0.0,  # Will be calculated later
                margin_pct=0.0,
                demand_units=product_input.demand_units,
                expected_revenue=0.0,  # Will be calculated later
                rules_applied=[],
            )

        explanations: List[Dict] = []

        # For each enabled rule, evaluate conditions and apply actions
        for rule in sorted_rules:
            if not rule.enabled:
                continue

            # Evaluate rule conditions for each product
            for product_id, product_input in products.items():
                # Check if rule applies to this product based on scope
                if not self._rule_applies_to_product(rule, product_input):
                    continue

                # Evaluate all conditions (AND logic)
                conditions_met = True
                for condition in rule.conditions:
                    if not self._evaluate_condition(condition, product_input, context):
                        conditions_met = False
                        break

                if conditions_met:
                    # Apply rule actions to the product
                    original_price = product_outputs[product_id].final_price
                    new_price = self._apply_actions(
                        rule.actions, product_outputs[product_id], product_input
                    )
                    product_outputs[product_id].final_price = new_price

                    # Calculate price change percentage
                    if original_price != 0:
                        price_change_pct = ((new_price - original_price) / original_price) * 100
                    else:
                        price_change_pct = 0.0 if new_price == 0 else float('inf')
                    product_outputs[product_id].price_change_pct = price_change_pct

                    # Record that this rule was applied
                    product_outputs[product_id].rules_applied.append(rule.id)

                    # Add explanation
                    explanations.append(
                        {
                            "rule_id": rule.id,
                            "rule_name": rule.name,
                            "conditions_matched": [
                                {
                                    "field": cond.field,
                                    "operator": cond.operator.value,
                                    "value": cond.value,
                                }
                                for cond in rule.conditions
                            ],
                            "actions_applied": [
                                {
                                    "action_type": action.action_type.value,
                                    "value": action.value,
                                    "target_product_id": action.target_product_id,
                                }
                                for action in rule.actions
                            ],
                            "product_id": product_id,
                            "original_price": original_price,
                            "new_price": new_price,
                        }
                    )

        # Calculate derived fields (margin, expected revenue)
        for product_output in product_outputs.values():
            # Margin = price - cost
            product_output.margin = product_output.final_price - product_output.cost
            # Margin percentage
            if product_output.final_price != 0:
                product_output.margin_pct = (product_output.margin / product_output.final_price) * 100
            else:
                product_output.margin_pct = 0.0
            # Expected revenue = final price * demand units (adjusted for elasticity later in scenario engine)
            product_output.expected_revenue = product_output.final_price * product_output.demand_units

        return product_outputs, explanations

    def _rule_applies_to_product(self, rule: PricingRule, product_input: ProductInput) -> bool:
        """Check if a rule applies to a product based on scope."""
        if rule.scope == "global":
            return True
        elif rule.scope == "category":
            return product_input.category.upper() == rule.name.upper()
        elif rule.scope == "product":
            return rule.scope == product_input.id
        return True  # Unknown scope defaults to global for safety

    def _evaluate_condition(
        self, condition: PricingRuleCondition, product_input: ProductInput, context: Dict[str, Any]
    ) -> bool:
        """Evaluate a single condition against a product."""
        # Get the field value from product_input or context
        if hasattr(product_input, condition.field):
            field_value = getattr(product_input, condition.field)
        elif condition.field in context:
            field_value = context[condition.field]
        else:
            logger.warning(
                f"Field '{condition.field}' not found in product or context for condition evaluation"
            )
            return False

        # Evaluate based on operator
        operator = condition.operator
        value = condition.value

        if operator == Operator.EQ:
            return field_value == value
        elif operator == Operator.NE:
            return field_value != value
        elif operator == Operator.GT:
            return field_value > value
        elif operator == Operator.GTE:
            return field_value >= value
        elif operator == Operator.LT:
            return field_value < value
        elif operator == Operator.LTE:
            return field_value <= value
        elif operator == Operator.IN:
            return field_value in value
        elif operator == Operator.CONTAINS:
            return value in field_value
        elif operator == Operator.BETWEEN:
            if isinstance(value, (list, tuple)) and len(value) == 2:
                return value[0] <= field_value <= value[1]
            else:
                logger.error(f"Invalid value for BETWEEN operator: {value}")
                return False
        else:
            logger.error(f"Unsupported operator: {operator}")
            return False

    def _apply_actions(
        self,
        actions: List[PricingRuleAction],
        product_output: ProductOutput,
        product_input: ProductInput,
    ) -> float:
        """Apply a list of actions to a product and return the new price."""
        price = product_output.final_price  # Start with current price (may have been modified by previous rules)
        for action in actions:
            if action.action_type == ActionType.SET_PRICE:
                price = float(action.value)
            elif action.action_type == ActionType.MULTIPLY:
                price *= float(action.value)
            elif action.action_type == ActionType.ADD:
                price += float(action.value)
            elif action.action_type == ActionType.APPLY_DISCOUNT:
                # value is discount percentage (e.g., 20 for 20% off)
                discount = float(action.value)
                price *= (1 - discount / 100)
            elif action.action_type == ActionType.SET_MARGIN:
                # value is margin percentage (e.g., 30 for 30% margin)
                # price = cost / (1 - margin/100)
                margin = float(action.value)
                if margin >= 100:
                    logger.warning(
                        f"Margin {margin}% is too high (>=100%), setting price to cost"
                    )
                    price = product_input.cost
                else:
                    price = product_input.cost / (1 - margin / 100)
            else:
                logger.warning(f"Unknown action type: {action.action_type}")
        return max(price, 0)  # Ensure price is not negative

    def get_active_rules(self) -> List[Dict]:
        """Return a list of active rule summaries."""
        active_rules = []
        for rule in self.rules:
            if rule.enabled:
                active_rules.append(
                    {
                        "id": rule.id,
                        "name": rule.name,
                        "description": rule.description,
                        "priority": rule.priority,
                        "scope": rule.scope,
                        "version": rule.version,
                    }
                )
        return active_rules

    def validate_rule(self, rule: PricingRule) -> List[str]:
        """Validate a rule and return a list of error messages (empty if valid)."""
        errors = []
        if not rule.conditions:
            errors.append("Rule must have at least one condition")
        if not rule.actions:
            errors.append("Rule must have at least one action")
        # Additional validations can be added here
        return errors