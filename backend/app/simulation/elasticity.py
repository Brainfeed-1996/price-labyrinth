from typing import List, Dict, Any, Optional
import numpy as np
import logging
from app.models.base import ElasticityModel
from datetime import datetime

logger = logging.getLogger(__name__)


class ElasticityCalculator:
    @staticmethod
    def train_model(prices: List[float], demands: List[float]) -> ElasticityModel:
        """
        Train an elasticity model using linear regression on log(demand) vs price.
        Returns an ElasticityModel instance.
        """
        if len(prices) < 2 or len(demands) < 2:
            raise ValueError("At least two data points are required for training.")
        if len(prices) != len(demands):
            raise ValueError("Prices and demands must have the same length.")

        # Convert to numpy arrays
        prices_np = np.array(prices, dtype=float)
        demands_np = np.array(demands, dtype=float)

        # Avoid log(0) by adding a small epsilon if any demand is zero
        epsilon = 1e-10
        log_demands = np.log(demands_np + epsilon)

        # Perform linear regression: log(demand) = intercept + slope * price
        # Using numpy polyfit with degree 1
        slope, intercept = np.polyfit(prices_np, log_demands, 1)

        # Calculate predicted values and R-squared
        log_demands_pred = intercept + slope * prices_np
        ss_res = np.sum((log_demands - log_demands_pred) ** 2)
        ss_tot = np.sum((log_demands - np.mean(log_demands)) ** 2)
        if ss_tot == 0:
            r2_score = 0.0
        else:
            r2_score = 1 - (ss_res / ss_tot)

        # The price elasticity is the slope (which is the derivative of log(demand) w.r.t price)
        price_elasticity = slope

        # Create an ElasticityModel instance
        # Note: We don't have a product_id from the training data, so we'll set it to a placeholder.
        # In a real scenario, the product_id would be passed in or known from context.
        model = ElasticityModel(
            id=f"elasticity_{int(datetime.now().timestamp())}",
            product_id="unknown",  # This should be set by the caller
            price_elasticity=price_elasticity,
            intercept=intercept,
            r2_score=r2_score,
            training_data_points=len(prices),
            last_trained=datetime.now(),
            model_type="linear"
        )
        return model

    @staticmethod
    def predict_demand_change(elasticity: float, price_change_pct: float) -> float:
        """
        Predict the percentage change in demand given a price change percentage and elasticity.
        Formula: demand_change_pct = elasticity * price_change_pct
        """
        return elasticity * price_change_pct

    @staticmethod
    def batch_predict(
        price_changes: Dict[str, float],
        elasticity_models: List[ElasticityModel]
    ) -> Dict[str, float]:
        """
        Predict demand changes for multiple products given their price changes and elasticity models.
        :param price_changes: dict mapping product_id to price change percentage
        :param elasticity_models: list of ElasticityModel instances
        :return: dict mapping product_id to predicted demand change percentage
        """
        # Build a lookup map from product_id to elasticity model
        model_by_product_id = {model.product_id: model for model in elasticity_models}
        results = {}
        for product_id, price_change in price_changes.items():
            model = model_by_product_id.get(product_id)
            if model:
                demand_change = ElasticityCalculator.predict_demand_change(
                    model.price_elasticity, price_change
                )
                results[product_id] = demand_change
            else:
                # If no model found, assume no change
                results[product_id] = 0.0
                logger.warning(f"No elasticity model found for product {product_id}")
        return results


def build_elasticity_summary(model: ElasticityModel) -> Dict[str, Any]:
    """
    Build a summary dictionary for an elasticity model, including a string interpretation of the elasticity.
    """
    elasticity = model.price_elasticity
    if elasticity == 0:
        interpretation = "Perfectly inelastic"
    elif 0 < abs(elasticity) < 1:
        interpretation = "Relatively inelastic"
    elif abs(elasticity) == 1:
        interpretation = "Unit elastic"
    elif abs(elasticity) > 1:
        interpretation = "Relatively elastic"
    else:
        interpretation = "Unknown"

    # Add sign interpretation
    if elasticity < 0:
        sign_interpretation = "Negative (price increase leads to demand decrease)"
    elif elasticity > 0:
        sign_interpretation = "Positive (price increase leads to demand increase)"
    else:
        sign_interpretation = "Zero"

    return {
        "model_id": model.id,
        "product_id": model.product_id,
        "price_elasticity": model.price_elasticity,
        "price_elasticity_interpretation": interpretation,
        "price_elasticity_sign_interpretation": sign_interpretation,
        "intercept": model.intercept,
        "r2_score": model.r2_score,
        "training_data_points": model.training_data_points,
        "last_trained": model.last_trained.isoformat() if model.last_trained else None,
        "model_type": model.model_type
    }