import math
import pytest
from app.simulation.elasticity import ElasticityCalculator
from app.models.base import ElasticityModel

def test_elasticity_model_training():
    """
    Test elasticity model training with synthetic data.
    We know that for a linear relationship: demand = a - b * price, the elasticity is negative.
    We'll create synthetic data with a known elasticity.
    """
    # Synthetic data: demand = 100 - 2 * price
    # So when price increases by 1, demand decreases by 2.
    # Elasticity = (dQ/dP) * (P/Q) = -2 * (P/Q)
    # We'll compute the elasticity at a specific point, but note that our model assumes constant elasticity? 
    # Actually, we are fitting a linear regression on log(demand) vs price, which assumes constant elasticity (exponential model).
    # Let's generate data from an exponential model: demand = exp(intercept + slope * price)
    # Then elasticity = slope (constant).
    # We'll set slope = -0.5, intercept = 5.0 -> demand = exp(5 - 0.5 * price)
    import math
    prices = [10.0, 12.0, 14.0, 16.0, 18.0]
    demands = [math.exp(5 - 0.5 * p) for p in prices]  # This gives elasticity = -0.5

    model = ElasticityCalculator.train_model(prices, demands)

    # Check that the model is an ElasticityModel instance
    assert isinstance(model, ElasticityModel)
    # Check that the price_elasticity is close to -0.5 (since we used that slope)
    # Note: the model's price_elasticity is the slope of log(demand) vs price, which we set to -0.5.
    assert abs(model.price_elasticity - (-0.5)) < 0.01
    # Check that r2_score is close to 1.0 (since the data is perfectly generated from the model)
    assert model.r2_score > 0.99
    # Check that training_data_points is 5
    assert model.training_data_points == 5


def test_negative_elasticity_prediction():
    """
    Test negative elasticity prediction: when price increases, demand decreases.
    """
    # Train a model with negative elasticity
    prices = [10.0, 20.0, 30.0]
    # demand = 100 * exp(-0.1 * price) -> elasticity = -0.1
    demands = [100 * math.exp(-0.1 * p) for p in prices]
    model = ElasticityCalculator.train_model(prices, demands)

    # Predict demand change for a 10% price increase
    price_change_pct = 10.0
    demand_change_pct = ElasticityCalculator.predict_demand_change(model.price_elasticity, price_change_pct)
    # Expected: -0.1 * 10 = -1.0% (demand decreases by 1%)
    assert abs(demand_change_pct - (-1.0)) < 0.001

    # Predict for a price decrease
    price_change_pct = -10.0
    demand_change_pct = ElasticityCalculator.predict_demand_change(model.price_elasticity, price_change_pct)
    # Expected: -0.1 * (-10) = 1.0% (demand increases by 1%)
    assert abs(demand_change_pct - 1.0) < 0.001


def test_positive_elasticity_prediction():
    """
    Test positive elasticity prediction: when price increases, demand increases (Giffen good, but we test the math).
    """
    # Train a model with positive elasticity
    prices = [10.0, 20.0, 30.0]
    # demand = 100 * exp(0.1 * price) -> elasticity = 0.1
    demands = [100 * math.exp(0.1 * p) for p in prices]
    model = ElasticityCalculator.train_model(prices, demands)

    # Predict demand change for a 10% price increase
    price_change_pct = 10.0
    demand_change_pct = ElasticityCalculator.predict_demand_change(model.price_elasticity, price_change_pct)
    # Expected: 0.1 * 10 = 1.0% (demand increases by 1%)
    assert abs(demand_change_pct - 1.0) < 0.001


def test_batch_prediction():
    """
    Test batch prediction for multiple products.
    """
    # Create two elasticity models
    # Model 1: elasticity = -0.5
    prices1 = [10.0, 20.0, 30.0]
    demands1 = [math.exp(5 - 0.5 * p) for p in prices1]
    model1 = ElasticityCalculator.train_model(prices1, demands1)
    model1.product_id = "PROD-1"

    # Model 2: elasticity = 0.5
    prices2 = [10.0, 20.0, 30.0]
    demands2 = [math.exp(5 + 0.5 * p) for p in prices2]
    model2 = ElasticityCalculator.train_model(prices2, demands2)
    model2.product_id = "PROD-2"

    elasticity_models = [model1, model2]

    # Price changes: PROD-1: +10%, PROD-2: -10%
    price_changes = {
        "PROD-1": 10.0,
        "PROD-2": -10.0
    }

    results = ElasticityCalculator.batch_predict(price_changes, elasticity_models)

    # For PROD-1: -0.5 * 10 = -5.0%
    assert abs(results["PROD-1"] - (-5.0)) < 0.001
    # For PROD-2: 0.5 * (-10) = -5.0%
    assert abs(results["PROD-2"] - (-5.0)) < 0.001

    # Test with a product ID that has no model
    price_changes_no_model = {
        "PROD-1": 10.0,
        "PROD-3": 10.0  # No model for PROD-3
    }
    results_no_model = ElasticityCalculator.batch_predict(price_changes_no_model, elasticity_models)
    # PROD-1: -0.5 * 10 = -5.0%
    assert abs(results_no_model["PROD-1"] - (-5.0)) < 0.001
    # PROD-3: no model -> 0.0
    assert results_no_model["PROD-3"] == 0.0