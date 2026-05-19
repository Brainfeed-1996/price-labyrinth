package engine

import (
	"fmt"
	"math"
	"time"

	"price-labyrinth/core/types"
)

// Simulator handles scenario simulation
type Simulator struct {
	engine *Engine
}

// NewSimulator creates a new simulator with the given engine
func NewSimulator(engine *Engine) *Simulator {
	return &Simulator{engine: engine}
}

// ScenarioConfig holds configuration for scenario execution
type ScenarioConfig struct {
	ElasticityModel *types.ElasticityModel
}

// RunScenario executes a scenario and returns the result
func (s *Simulator) RunScenario(scenario types.ScenarioInput, products []types.ProductInput, config *ScenarioConfig) types.SimulationResult {
	start := time.Now()

	// Apply price overrides if any
	var workingProducts []types.ProductInput
	overrideMap := scenario.PriceOverrides
	for _, p := range products {
		pp := p
		if override, ok := overrideMap[p.ID]; ok {
			pp.BasePrice = override
		}
		workingProducts = append(workingProducts, pp)
	}

	// Load working products into engine
	s.engine.LoadProducts(workingProducts)

	// Evaluate rules
	outputs, explanations := s.engine.Evaluate()

	// Apply elasticity if available
	var elasticityApplied bool
	elasticityModel := config.ElasticityModel
	if elasticityModel != nil && elasticityModel.PriceElasticity != 0 {
		elasticityApplied = true
		for i := range outputs {
			out := &outputs[i]
			basePrice := 0.0
			// find base price from products
			for _, p := range workingProducts {
				if p.ID == out.ID {
					basePrice = p.BasePrice
					break
				}
			}
			if basePrice > 0 {
				priceChangePct := (out.FinalPrice - basePrice) / basePrice * 100
				demandAdj := elasticityModel.PriceElasticity * priceChangePct / 100
				out.DemandUnits = out.DemandUnits * (1 + demandAdj)
			}
		}
	}

	// Calculate revenue metrics
	var totalRevenue, totalUnits float64
	for _, o := range outputs {
		totalRevenue += o.FinalPrice * o.DemandUnits
		totalUnits += o.DemandUnits
	}

	baseRevenue := 0.0
	for _, p := range products {
		baseRevenue += p.BasePrice * p.DemandUnits
	}

	scenarioAppliedRules := make(map[string]bool)
	for _, e := range explanations {
		scenarioAppliedRules[e.RuleID] = true
	}
	var appliedRuleIDs []string
	for id := range scenarioAppliedRules {
		appliedRuleIDs = append(appliedRuleIDs, id)
	}

	avgPrice := 0.0
	if totalUnits > 0 {
		avgPrice = totalRevenue / totalUnits
	}

	revenueLift := 0.0
	if baseRevenue > 0 {
		revenueLift = (totalRevenue - baseRevenue) / baseRevenue * 100
	}

	confidence := 0.85
	if elasticityModel != nil {
		confidence = math.Min(1.0, math.Sqrt(float64(elasticityModel.TrainingDataPoints)/1000.0)) * elasticityModel.R2Score
	}

	latency := float64(time.Since(start).Microseconds()) / 1000.0

	return types.SimulationResult{
		ScenarioID:        scenario.ID,
		GeneratedRevenue:  totalRevenue,
		BaseRevenue:       baseRevenue,
		RevenueLiftPct:    revenueLift,
		SimulatedUnits:    totalUnits,
		PricePerUnitAvg:   avgPrice,
		ElasticityApplied: elasticityApplied,
		RulesApplied:      appliedRuleIDs,
		Explanation:       explanations,
		ConfidenceScore:   confidence,
		LatencyMs:         latency,
	}
}

// CompareScenarios runs multiple scenarios and returns a comparison
func (s *Simulator) CompareScenarios(scenarios []types.ScenarioInput, products []types.ProductInput, comparisonName string, configs []*ScenarioConfig) types.ScenarioComparison {
	results := make([]types.SimulationResult, 0, len(scenarios))
	for i, scen := range scenarios {
		cfg := &ScenarioConfig{}
		if len(configs) > i && configs[i] != nil {
			cfg = configs[i]
		}
		result := s.RunScenario(scen, products, cfg)
		results = append(results, result)
	}

	// Find winner (highest revenue lift)
	bestIdx := 0
	for i := 1; i < len(results); i++ {
		if results[i].RevenueLiftPct > results[bestIdx].RevenueLiftPct {
			bestIdx = i
		}
	}
	winnerID := results[bestIdx].ScenarioID

	rec := fmt.Sprintf("Best scenario: %s with %.2f%% revenue lift", scenarios[bestIdx].Name, results[bestIdx].RevenueLiftPct)

	return types.ScenarioComparison{
		ID:             fmt.Sprintf("cmp-%d", time.Now().UnixNano()),
		ComparisonName: comparisonName,
		Scenarios:      results,
		WinnerID:       &winnerID,
		Recommendation: rec,
		CreatedAt:      time.Now(),
	}
}