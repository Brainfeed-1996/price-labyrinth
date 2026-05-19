package engine

import (
	"fmt"
	"math"
	"sort"
	"strings"

	"price-labyrinth/core/types"

	"github.com/inconshreveable/log15"
)

var log = log15.New("module", "engine")

// EngineConfig configures the rule engine
type EngineConfig struct {
	Tolerance      float64
	MaxIterations  int
}

// Engine is the main rule evaluation engine
type Engine struct {
	config EngineConfig
	rules  []types.PricingRule
	products []types.ProductInput
}

// NewEngine creates a new rule engine with the given config
func NewEngine(config EngineConfig) *Engine {
	if config.Tolerance == 0 {
		config.Tolerance = 0.001
	}
	if config.MaxIterations == 0 {
		config.MaxIterations = 100
	}
	return &Engine{config: config}
}

// LoadRules loads pricing rules into the engine, checking for duplicate IDs
func (e *Engine) LoadRules(rules []types.PricingRule) error {
	seen := make(map[string]bool)
	for _, r := range rules {
		if seen[r.ID] {
			return fmt.Errorf("duplicate rule ID: %s", r.ID)
		}
		seen[r.ID] = true
	}
	e.rules = rules
	log.Info("rules loaded", "count", len(rules))
	return nil
}

// LoadProducts loads product inputs into the engine
func (e *Engine) LoadProducts(products []types.ProductInput) {
	e.products = products
}

// Evaluate runs all rules against all products and returns outputs + explanations
func (e *Engine) Evaluate() ([]types.ProductOutput, []types.DecisionExplanation) {
	// sort rules by priority ascending (lower = applied first, higher = applied last → wins)
	sort.SliceStable(e.rules, func(i, j int) bool {
		if e.rules[i].Priority != e.rules[j].Priority {
			return e.rules[i].Priority < e.rules[j].Priority // low priority applied first
		}
		si := scopeWeight(e.rules[i].Scope)
		sj := scopeWeight(e.rules[j].Scope)
		return si > sj // same priority: scope specificity tie-breaker
	})

	// filter enabled only
	var active []types.PricingRule
	for _, r := range e.rules {
		if r.Enabled {
			active = append(active, r)
		}
	}

	productMap := make(map[string]*types.ProductOutput)
	for i := range e.products {
		p := e.products[i]
		productMap[p.ID] = &types.ProductOutput{
			ID:         p.ID,
			Name:       p.Name,
			Category:   p.Category,
			BasePrice:  p.BasePrice,
			FinalPrice: p.BasePrice,
			Cost:       p.Cost,
			DemandUnits: p.DemandUnits,
			RulesApplied: []string{},
		}
	}

	var explanations []types.DecisionExplanation

	for _, rule := range active {
		matchedProducts := matchRuleConditions(rule, e.products)
		for _, product := range matchedProducts {
			out := productMap[product.ID]
			originalPrice := out.FinalPrice
			actionsApplied := []string{}

			for _, action := range rule.Actions {
				applyAction(out, action)
				actionsApplied = append(actionsApplied, string(action.ActionType))
			}

			explanations = append(explanations, types.DecisionExplanation{
				RuleID:            rule.ID,
				RuleName:          rule.Name,
				ConditionsMatched: extractConditions(rule.Conditions),
				ActionsApplied:    actionsApplied,
				ProductID:         product.ID,
				OriginalPrice:     originalPrice,
				NewPrice:          out.FinalPrice,
			})
			out.RulesApplied = append(out.RulesApplied, rule.ID)
		}
	}

	// Finalize outputs: calculate margin, revenue, price_change_pct
	var outputs []types.ProductOutput
	for _, p := range productMap {
		if p.BasePrice > 0 {
			p.PriceChangePct = (p.FinalPrice - p.BasePrice) / p.BasePrice * 100
		}
		p.Margin = p.FinalPrice - p.Cost
		if p.FinalPrice > 0 {
			p.MarginPct = p.Margin / p.FinalPrice * 100
		}
		p.ExpectedRevenue = p.FinalPrice * p.DemandUnits
		outputs = append(outputs, *p)
	}
	return outputs, explanations
}

// TotalBaseRevenue calculates the total base revenue of all products
func (e *Engine) TotalBaseRevenue() float64 {
	total := 0.0
	for _, p := range e.products {
		total += p.BasePrice * p.DemandUnits
	}
	return total
}

func scopeWeight(scope string) int {
	switch scope {
	case "product":
		return 3
	case "category":
		return 2
	default:
		return 1 // global
	}
}

func matchRuleConditions(rule types.PricingRule, products []types.ProductInput) []types.ProductInput {
	var matched []types.ProductInput
	for _, p := range products {
		if allConditionsMatch(rule.Conditions, p) {
			matched = append(matched, p)
		}
	}
	return matched
}

func allConditionsMatch(conditions []types.RuleCondition, product types.ProductInput) bool {
	// group conditions by logical_group
	groups := make(map[string][]types.RuleCondition)
	for _, c := range conditions {
		g := c.LogicalGroup
		if g == "" {
			g = "default"
		}
		groups[g] = append(groups[g], c)
	}
	// all groups must be AND-ed together
	for _, group := range groups {
		if !groupMatch(group, product) {
			return false
		}
	}
	return true
}

func groupMatch(conditions []types.RuleCondition, product types.ProductInput) bool {
	// All conditions in a group must match (AND semantics)
	for _, c := range conditions {
		if !conditionMatches(c, product) {
			return false
		}
	}
	return true
}

func conditionMatches(c types.RuleCondition, product types.ProductInput) bool {
	// Try string field value first (for category, name, etc.)
	strFieldVal := getFieldStringValue(product, c.Field)
	if strFieldVal != "" && (c.Operator == types.OpEQ || c.Operator == types.OpNE || c.Operator == types.OpContains) {
		switch c.Operator {
		case types.OpEQ:
			strVal, ok := c.Value.(string)
			if !ok { return false }
			return strings.EqualFold(strFieldVal, strVal)
		case types.OpNE:
			strVal, ok := c.Value.(string)
			if !ok { return true }
			return !strings.EqualFold(strFieldVal, strVal)
		case types.OpContains:
			strVal, ok := c.Value.(string)
			if !ok { return false }
			return strings.Contains(strings.ToLower(strFieldVal), strings.ToLower(strVal))
		}
	}

	// Numeric field value
	fieldVal := getFieldValue(product, c.Field)
	// toNum converts int or float64 to float64
	toNum := func(v interface{}) (float64, bool) {
		switch x := v.(type) {
		case float64:
			return x, true
		case int:
			return float64(x), true
		case int64:
			return float64(x), true
		}
		return 0, false
	}
	switch c.Operator {
	case types.OpEQ:
		v, ok := toNum(c.Value)
		if !ok { return false }
		return math.Abs(fieldVal-v) < 0.0001
	case types.OpNE:
		v, ok := toNum(c.Value)
		if !ok { return true }
		return math.Abs(fieldVal-v) >= 0.0001
	case types.OpGT:
		v, ok := toNum(c.Value)
		if !ok { return false }
		return fieldVal > v
	case types.OpGTE:
		v, ok := toNum(c.Value)
		if !ok { return false }
		return fieldVal >= v
	case types.OpLT:
		v, ok := toNum(c.Value)
		if !ok { return false }
		return fieldVal < v
	case types.OpLTE:
		v, ok := toNum(c.Value)
		if !ok { return false }
		return fieldVal <= v
	case types.OpBetween:
		arr, ok := c.Value.([]interface{})
		if !ok || len(arr) != 2 { return false }
		low, ok1 := toNum(arr[0]); high, ok2 := toNum(arr[1])
		if !ok1 || !ok2 { return false }
		return fieldVal >= low && fieldVal <= high
	case types.OpIN:
		arr, ok := c.Value.([]interface{})
		if !ok { return false }
		targetField := fmt.Sprintf("%v", fieldVal)
		for _, item := range arr {
			if fmt.Sprintf("%v", item) == targetField { return true }
		}
		return false
	case types.OpContains:
		strVal, ok := c.Value.(string)
		if !ok { return false }
		return strings.Contains(strings.ToLower(fmt.Sprintf("%v", fieldVal)), strings.ToLower(strVal))
	default:
		log.Warn("unknown operator", "op", c.Operator)
		return false
	}
}

// getFieldStringValue retrieves string-valued fields for string comparisons
func getFieldStringValue(product types.ProductInput, field string) string {
	switch strings.ToLower(field) {
	case "category":
		return product.Category
	case "name":
		return product.Name
	case "id":
		return product.ID
	default:
		return ""
	}
}

func getFieldValue(product types.ProductInput, field string) float64 {
	switch strings.ToLower(field) {
	case "base_price", "baseprice":
		return product.BasePrice
	case "cost":
		return product.Cost
	case "demand_units", "demandunits":
		return product.DemandUnits
	case "margin_pct", "marginpct":
		if product.BasePrice > 0 {
			return (product.BasePrice - product.Cost) / product.BasePrice * 100
		}
		return 0
	default:
		return 0
	}
}

func applyAction(output *types.ProductOutput, action types.RuleAction) {
	switch action.ActionType {
	case types.ActionSetPrice:
		output.FinalPrice = action.Value
	case types.ActionMultiply:
		output.FinalPrice *= action.Value
	case types.ActionAdd:
		output.FinalPrice += action.Value
	case types.ActionDiscount:
		output.FinalPrice *= (1 - action.Value/100)
	case types.ActionMargin:
		if action.Value < 1 {
			if action.Value > 0 {
				output.FinalPrice = output.Cost / (1 - action.Value)
			}
		} else {
			output.FinalPrice = output.Cost / (1 - action.Value/100)
		}
	}
}

func extractConditions(conditions []types.RuleCondition) []string {
	var out []string
	for _, c := range conditions {
		out = append(out, fmt.Sprintf("%s %s %v", c.Field, c.Operator, c.Value))
	}
	return out
}