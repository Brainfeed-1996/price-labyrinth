package engine

import (
	"testing"
	"time"

	"price-labyrinth/core/types"
)

func TestRuleEvaluation(t *testing.T) {
	eng := NewEngine(EngineConfig{Tolerance: 0.001, MaxIterations: 100})

	rules := []types.PricingRule{
		{
			ID:          "rule1",
			Name:        "Test Rule",
			Description: nil,
			Conditions: []types.RuleCondition{
				{Field: "base_price", Operator: types.OpGT, Value: 10.0},
			},
			Actions: []types.RuleAction{
				{ActionType: types.ActionMultiply, Value: 1.1},
			},
			Priority: 1,
			Enabled:  true,
			Scope:    "global",
			Version:  1,
			CreatedAt: time.Now(),
			UpdatedAt: time.Now(),
		},
	}
	err := eng.LoadRules(rules)
	if err != nil {
		t.Fatalf("Failed to load rules: %v", err)
	}

	products := []types.ProductInput{
		{
			ID:          "p1",
			Name:        "Product 1",
			Category:    "Cat1",
			Cost:        5.0,
			BasePrice:   15.0,
			DemandUnits: 100,
		},
		{
			ID:          "p2",
			Name:        "Product 2",
			Category:    "Cat1",
			Cost:        5.0,
			BasePrice:   8.0,
			DemandUnits: 200,
		},
	}
	eng.LoadProducts(products)

	outputs, explanations := eng.Evaluate()

	// Only p1 should be affected because its base_price > 10
	if len(outputs) != 2 {
		t.Fatalf("Expected 2 outputs, got %d", len(outputs))
	}
	var out1, out2 types.ProductOutput
	for _, o := range outputs {
		if o.ID == "p1" {
			out1 = o
		} else if o.ID == "p2" {
			out2 = o
		}
	}
	if out1.FinalPrice != 15.0*1.1 {
		t.Errorf("Expected p1 final price 16.5, got %.2f", out1.FinalPrice)
	}
	if out2.FinalPrice != 8.0 {
		t.Errorf("Expected p2 final price unchanged 8.0, got %.2f", out2.FinalPrice)
	}
	if len(explanations) != 1 {
		t.Errorf("Expected 1 explanation, got %d", len(explanations))
	}
	if explanations[0].RuleID != "rule1" {
		t.Errorf("Expected explanation for rule1, got %s", explanations[0].RuleID)
	}
}

func TestRuleWithConditions(t *testing.T) {
	eng := NewEngine(EngineConfig{Tolerance: 0.001, MaxIterations: 100})

	rules := []types.PricingRule{
		{
			ID:          "rule2",
			Name:        "Category Rule",
			Description: nil,
			Conditions: []types.RuleCondition{
				{Field: "category", Operator: types.OpEQ, Value: "Electronics"},
			},
			Actions: []types.RuleAction{
				{ActionType: types.ActionAdd, Value: 5.0},
			},
			Priority: 1,
			Enabled:  true,
			Scope:    "category",
			Version:  1,
			CreatedAt: time.Now(),
			UpdatedAt: time.Now(),
		},
	}
	if err := eng.LoadRules(rules); err != nil {
		t.Fatalf("Failed to load rules: %v", err)
	}

	products := []types.ProductInput{
		{
			ID:          "p1",
			Name:        "Phone",
			Category:    "Electronics",
			Cost:        100.0,
			BasePrice:   150.0,
			DemandUnits: 50,
		},
		{
			ID:          "p2",
			Name:        "Shirt",
			Category:    "Clothing",
			Cost:        10.0,
			BasePrice:   25.0,
			DemandUnits: 100,
		},
	}
	eng.LoadProducts(products)

	_, explanations := eng.Evaluate()

	if len(explanations) != 1 {
		t.Errorf("Expected 1 explanation, got %d", len(explanations))
	}
	if explanations[0].RuleID != "rule2" {
		t.Errorf("Expected explanation for rule2, got %s", explanations[0].RuleID)
	}
}

func TestRuleApplyDiscount(t *testing.T) {
	eng := NewEngine(EngineConfig{Tolerance: 0.001, MaxIterations: 100})

	rules := []types.PricingRule{
		{
			ID:          "rule3",
			Name:        "Discount Rule",
			Description: nil,
			Conditions: []types.RuleCondition{
				{Field: "base_price", Operator: types.OpGTE, Value: 100.0},
			},
			Actions: []types.RuleAction{
				{ActionType: types.ActionDiscount, Value: 10.0}, // 10% discount
			},
			Priority: 1,
			Enabled:  true,
			Scope:    "global",
			Version:  1,
			CreatedAt: time.Now(),
			UpdatedAt: time.Now(),
		},
	}
	if err := eng.LoadRules(rules); err != nil {
		t.Fatalf("Failed to load rules: %v", err)
	}

	products := []types.ProductInput{
		{
			ID:          "p1",
			Name:        "Laptop",
			Category:    "Electronics",
			Cost:        800.0,
			BasePrice:   1200.0,
			DemandUnits: 10,
		},
	}
	eng.LoadProducts(products)

	outputs, _ := eng.Evaluate()

	if len(outputs) != 1 {
		t.Fatalf("Expected 1 output, got %d", len(outputs))
	}
	out := outputs[0]
	expected := 1200.0 * (1 - 10.0/100.0) // 1080
	if out.FinalPrice != expected {
		t.Errorf("Expected final price %.2f after 10%% discount, got %.2f", expected, out.FinalPrice)
	}
}

func TestRuleMultiply(t *testing.T) {
	eng := NewEngine(EngineConfig{Tolerance: 0.001, MaxIterations: 100})

	rules := []types.PricingRule{
		{
			ID:          "rule4",
			Name:        "Multiply Rule",
			Description: nil,
			Conditions: []types.RuleCondition{
				{Field: "demand_units", Operator: types.OpGT, Value: 50.0},
			},
			Actions: []types.RuleAction{
				{ActionType: types.ActionMultiply, Value: 0.9},
			},
			Priority: 1,
			Enabled:  true,
			Scope:    "global",
			Version:  1,
			CreatedAt: time.Now(),
			UpdatedAt: time.Now(),
		},
	}
	if err := eng.LoadRules(rules); err != nil {
		t.Fatalf("Failed to load rules: %v", err)
	}

	products := []types.ProductInput{
		{
			ID:          "p1",
			Name:        "Item",
			Category:    "Cat",
			Cost:        10.0,
			BasePrice:   20.0,
			DemandUnits: 100,
		},
	}
	eng.LoadProducts(products)

	outputs, _ := eng.Evaluate()

	if len(outputs) != 1 {
		t.Fatalf("Expected 1 output, got %d", len(outputs))
	}
	out := outputs[0]
	expected := 20.0 * 0.9
	if out.FinalPrice != expected {
		t.Errorf("Expected final price %.2f after multiply by 0.9, got %.2f", expected, out.FinalPrice)
	}
}

func TestRuleAdd(t *testing.T) {
	eng := NewEngine(EngineConfig{Tolerance: 0.001, MaxIterations: 100})

	rules := []types.PricingRule{
		{
			ID:          "rule5",
			Name:        "Add Rule",
			Description: nil,
			Conditions: []types.RuleCondition{
				{Field: "cost", Operator: types.OpLT, Value: 50.0},
			},
			Actions: []types.RuleAction{
				{ActionType: types.ActionAdd, Value: 5.0},
			},
			Priority: 1,
			Enabled:  true,
			Scope:    "global",
			Version:  1,
			CreatedAt: time.Now(),
			UpdatedAt: time.Now(),
		},
	}
	if err := eng.LoadRules(rules); err != nil {
		t.Fatalf("Failed to load rules: %v", err)
	}

	products := []types.ProductInput{
		{
			ID:          "p1",
			Name:        "Cheap Item",
			Category:    "Cat",
			Cost:        30.0,
			BasePrice:   40.0,
			DemandUnits: 10,
		},
		{
			ID:          "p2",
			Name:        "Expensive Item",
			Category:    "Cat",
			Cost:        60.0,
			BasePrice:   80.0,
			DemandUnits: 10,
		},
	}
	eng.LoadProducts(products)

	outputs, _ := eng.Evaluate()

	if len(outputs) != 2 {
		t.Fatalf("Expected 2 outputs, got %d", len(outputs))
	}
	var outCheap, outExp types.ProductOutput
	for _, o := range outputs {
		if o.ID == "p1" {
			outCheap = o
		} else if o.ID == "p2" {
			outExp = o
		}
	}
	if outCheap.FinalPrice != 40.0+5.0 {
		t.Errorf("Expected cheap item final price 45.0, got %.2f", outCheap.FinalPrice)
	}
	if outExp.FinalPrice != 80.0 {
		t.Errorf("Expected expensive item final price unchanged 80.0, got %.2f", outExp.FinalPrice)
	}
}

func TestRuleSetMargin(t *testing.T) {
	eng := NewEngine(EngineConfig{Tolerance: 0.001, MaxIterations: 100})

	rules := []types.PricingRule{
		{
			ID:          "rule6",
			Name:        "Margin Rule",
			Description: nil,
			Conditions: []types.RuleCondition{
				{Field: "base_price", Operator: types.OpGT, Value: 0.0},
			},
			Actions: []types.RuleAction{
				{ActionType: types.ActionMargin, Value: 0.3}, // 30% margin
			},
			Priority: 1,
			Enabled:  true,
			Scope:    "global",
			Version:  1,
			CreatedAt: time.Now(),
			UpdatedAt: time.Now(),
		},
	}
	if err := eng.LoadRules(rules); err != nil {
		t.Fatalf("Failed to load rules: %v", err)
	}

	products := []types.ProductInput{
		{
			ID:          "p1",
			Name:        "Item",
			Category:    "Cat",
			Cost:        70.0,
			BasePrice:   100.0,
			DemandUnits: 10,
		},
	}
	eng.LoadProducts(products)

	outputs, _ := eng.Evaluate()

	if len(outputs) != 1 {
		t.Fatalf("Expected 1 output, got %d", len(outputs))
	}
	out := outputs[0]
	// margin = 0.3 => price = cost / (1 - 0.3) = 70 / 0.7 = 100
	expected := 70.0 / (1 - 0.3)
	if out.FinalPrice != expected {
		t.Errorf("Expected final price %.2f for 30%% margin, got %.2f", expected, out.FinalPrice)
	}
}

func TestElasticityApplication(t *testing.T) {
	eng := NewEngine(EngineConfig{Tolerance: 0.001, MaxIterations: 100})
	sim := NewSimulator(eng)

	rules := []types.PricingRule{
		{
			ID:          "rule7",
			Name:        "Price Increase Rule",
			Description: nil,
			Conditions: []types.RuleCondition{
				{Field: "base_price", Operator: types.OpGT, Value: 50.0},
			},
			Actions: []types.RuleAction{
				{ActionType: types.ActionMultiply, Value: 1.2}, // 20% increase
			},
			Priority: 1,
			Enabled:  true,
			Scope:    "global",
			Version:  1,
			CreatedAt: time.Now(),
			UpdatedAt: time.Now(),
		},
	}
	if err := eng.LoadRules(rules); err != nil {
		t.Fatalf("Failed to load rules: %v", err)
	}

	products := []types.ProductInput{
		{
			ID:          "p1",
			Name:        "Product",
			Category:    "Cat",
			Cost:        40.0,
			BasePrice:   60.0,
			DemandUnits: 100,
		},
	}
	eng.LoadProducts(products)

	elasticityModel := &types.ElasticityModel{
		ID:               "em1",
		ProductID:        "p1",
		PriceElasticity:  -1.5, // elastic: price up => demand down
		Intercept:        0,
		R2Score:          0.9,
		TrainingDataPoints: 500,
		LastTrained:      time.Now(),
		ModelType:        "linear",
	}

	scenario := types.ScenarioInput{
		ID:          "scen1",
		Name:        "Test Scenario",
		Description: nil,
	}
	config := &ScenarioConfig{ElasticityModel: elasticityModel}

	result := sim.RunScenario(scenario, products, config)

	// Without elasticity: price = 60 * 1.2 = 72, demand = 100
	// With elasticity: price change % = (72-60)/60*100 = 20%
	// demand adjustment = elasticity * priceChangePct/100 = -1.5 * 20/100 = -0.3
	// new demand = 100 * (1 - 0.3) = 70
	expectedPrice := 60.0 * 1.2
	expectedDemand := 100.0 * (1 + (-1.5)*20.0/100.0) // 100 * (1 - 0.3) = 70
	expectedRevenue := expectedPrice * expectedDemand

	if result.GeneratedRevenue != expectedRevenue {
		t.Errorf("Expected revenue %.2f, got %.2f", expectedRevenue, result.GeneratedRevenue)
	}
	if result.ElasticityApplied != true {
		t.Error("Expected elasticity to be applied")
	}
	if result.SimulatedUnits != expectedDemand {
		t.Errorf("Expected simulated units %.2f, got %.2f", expectedDemand, result.SimulatedUnits)
	}
}

func TestScenarioComparison(t *testing.T) {
	eng := NewEngine(EngineConfig{Tolerance: 0.001, MaxIterations: 100})
	sim := NewSimulator(eng)

	rules := []types.PricingRule{
		{
			ID:          "rule8",
			Name:        "Discount Rule",
			Description: nil,
			Conditions: []types.RuleCondition{
				{Field: "base_price", Operator: types.OpGT, Value: 50.0},
			},
			Actions: []types.RuleAction{
				{ActionType: types.ActionDiscount, Value: 10.0},
			},
			Priority: 1,
			Enabled:  true,
			Scope:    "global",
			Version:  1,
			CreatedAt: time.Now(),
			UpdatedAt: time.Now(),
		},
	}
	if err := eng.LoadRules(rules); err != nil {
		t.Fatalf("Failed to load rules: %v", err)
	}

	products := []types.ProductInput{
		{
			ID:          "p1",
			Name:        "Product A",
			Category:    "Cat",
			Cost:        30.0,
			BasePrice:   100.0,
			DemandUnits: 50,
		},
		{
			ID:          "p2",
			Name:        "Product B",
			Category:    "Cat",
			Cost:        20.0,
			BasePrice:   40.0,
			DemandUnits: 100,
		},
	}

	scen1 := types.ScenarioInput{
		ID:   "scen1",
		Name: "Scenario 1 - No Override",
	}
	scen2 := types.ScenarioInput{
		ID:   "scen2",
		Name: "Scenario 2 - Override to 80 on p1",
		PriceOverrides: map[string]float64{
			"p1": 80.0,
		},
	}

	scenarios := []types.ScenarioInput{scen1, scen2}

	comparison := sim.CompareScenarios(scenarios, products, "Test Comparison", nil)

	if len(comparison.Scenarios) != 2 {
		t.Errorf("Expected 2 scenario results, got %d", len(comparison.Scenarios))
	}
	if comparison.WinnerID == nil {
		t.Error("Expected a winner ID")
	}
	// Scenario 2 should win because it sets a higher price for p1 (80 vs 90 after discount? Wait: p1 base 100 -> discount 10% -> 90 in scen1, scen2 override to 80 then discount? Actually override sets base price to 80, then discount 10% -> 72. So scen1 yields 90 for p1, scen2 yields 72 for p1. So scen1 should have higher revenue.)
	// Let's compute: scen1: p1 final 90, revenue 90*50=4500; p2: 40->36 (10% discount) revenue 36*100=3600; total 8100.
	// scen2: p1 base overridden to 80 -> after discount 72, revenue 72*50=3600; p2 same as scen1 36*100=3600; total 7200.
	// So scen1 wins.
	if *comparison.WinnerID != "scen1" {
		t.Errorf("Expected winner scen1, got %s", *comparison.WinnerID)
	}
}

func TestPriorityOrdering(t *testing.T) {
	eng := NewEngine(EngineConfig{Tolerance: 0.001, MaxIterations: 100})

	// Two rules: low priority sets price to 100, high priority sets price to 200.
	// High priority should win.
	rules := []types.PricingRule{
		{
			ID:          "low",
			Name:        "Low Priority Rule",
			Description: nil,
			Conditions: []types.RuleCondition{
				{Field: "base_price", Operator: types.OpGT, Value: 0},
			},
			Actions: []types.RuleAction{
				{ActionType: types.ActionSetPrice, Value: 100.0},
			},
			Priority: 1,
			Enabled:  true,
			Scope:    "global",
			Version:  1,
			CreatedAt: time.Now(),
			UpdatedAt: time.Now(),
		},
		{
			ID:          "high",
			Name:        "High Priority Rule",
			Description: nil,
			Conditions: []types.RuleCondition{
				{Field: "base_price", Operator: types.OpGT, Value: 0},
			},
			Actions: []types.RuleAction{
				{ActionType: types.ActionSetPrice, Value: 200.0},
			},
			Priority: 10,
			Enabled:  true,
			Scope:    "global",
			Version:  1,
			CreatedAt: time.Now(),
			UpdatedAt: time.Now(),
		},
	}
	if err := eng.LoadRules(rules); err != nil {
		t.Fatalf("Failed to load rules: %v", err)
	}

	products := []types.ProductInput{
		{
			ID:          "p1",
			Name:        "Product",
			Category:    "Cat",
			Cost:        50.0,
			BasePrice:   150.0,
			DemandUnits: 10,
		},
	}
	eng.LoadProducts(products)

	outputs, explanations := eng.Evaluate()

	if len(outputs) != 1 {
		t.Fatalf("Expected 1 output, got %d", len(outputs))
	}
	out := outputs[0]
	if out.FinalPrice != 200.0 {
		t.Errorf("Expected final price 200.0 (high priority wins), got %.2f", out.FinalPrice)
	}
	// Should have explanation for high priority rule only? Actually both rules match, but we apply both? 
	// The engine applies all matching rules in order. So both actions would be applied: first set to 100, then set to 200 -> final 200.
	// So we expect two explanations.
	if len(explanations) != 2 {
		t.Errorf("Expected 2 explanations (both rules matched), got %d", len(explanations))
	}
}

func TestMultipleConditions(t *testing.T) {
	eng := NewEngine(EngineConfig{Tolerance: 0.001, MaxIterations: 100})

	rules := []types.PricingRule{
		{
			ID:          "rule9",
			Name:        "Multi Condition Rule",
			Description: nil,
			Conditions: []types.RuleCondition{
				{Field: "base_price", Operator: types.OpGT, Value: 30.0},
				{Field: "cost", Operator: types.OpLT, Value: 25.0},
			},
			Actions: []types.RuleAction{
				{ActionType: types.ActionAdd, Value: 5.0},
			},
			Priority: 1,
			Enabled:  true,
			Scope:    "global",
			Version:  1,
			CreatedAt: time.Now(),
			UpdatedAt: time.Now(),
		},
	}
	if err := eng.LoadRules(rules); err != nil {
		t.Fatalf("Failed to load rules: %v", err)
	}

	products := []types.ProductInput{
		{
			ID:          "p1",
			Name:        "Product A",
			Category:    "Cat",
			Cost:        20.0,
			BasePrice:   40.0,
			DemandUnits: 10,
		},
		{
			ID:          "p2",
			Name:        "Product B",
			Category:    "Cat",
			Cost:        30.0,
			BasePrice:   40.0,
			DemandUnits: 10,
		},
		{
			ID:          "p3",
			Name:        "Product C",
			Category:    "Cat",
			Cost:        20.0,
			BasePrice:   20.0,
			DemandUnits: 10,
		},
	}
	eng.LoadProducts(products)

	_, explanations := eng.Evaluate()

	// Only p1 matches both conditions (base_price>30 and cost<25). p2 fails cost condition (cost=30 not <25). p3 fails base_price condition.
	if len(explanations) != 1 {
		t.Errorf("Expected 1 explanation, got %d", len(explanations))
	}
	if explanations[0].RuleID != "rule9" {
		t.Errorf("Expected explanation for rule9, got %s", explanations[0].RuleID)
	}
	if explanations[0].ProductID != "p1" {
		t.Errorf("Expected explanation for product p1, got %s", explanations[0].ProductID)
	}
}