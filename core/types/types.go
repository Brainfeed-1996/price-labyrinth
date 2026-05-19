package types

import "time"

type Operator string
const (
    OpEQ              Operator = "eq"
    OpNE              Operator = "ne"
    OpGT              Operator = "gt"
    OpGTE             Operator = "gte"
    OpLT              Operator = "lt"
    OpLTE             Operator = "lte"
    OpIN              Operator = "in"
    OpBetween         Operator = "between"
    OpContains        Operator = "contains"
)

type ActionType string
const (
    ActionSetPrice    ActionType = "set_price"
    ActionMultiply    ActionType = "multiply"
    ActionAdd         ActionType = "add"
    ActionDiscount    ActionType = "apply_discount"
    ActionMargin      ActionType = "set_margin"
)

// RuleCondition represents a single condition in a pricing rule
type RuleCondition struct {
    Field        string      `json:"field"`
    Operator     Operator    `json:"operator"`
    Value        interface{} `json:"value"`
    LogicalGroup string      `json:"logical_group,omitempty"`
}

// RuleAction represents a single action in a pricing rule
type RuleAction struct {
    ActionType  ActionType `json:"action_type"`
    Value       float64    `json:"value"`
    ProductID   *string    `json:"product_id,omitempty"`
}

// PricingRule represents a complete pricing rule
type PricingRule struct {
    ID          string            `json:"id"`
    Name        string            `json:"name"`
    Description *string            `json:"description,omitempty"`
    Conditions  []RuleCondition   `json:"conditions"`
    Actions     []RuleAction      `json:"actions"`
    Priority    int               `json:"priority"`
    Enabled     bool              `json:"enabled"`
    Scope       string            `json:"scope"`
    Version     int               `json:"version"`
    CreatedAt   time.Time         `json:"created_at"`
    UpdatedAt   time.Time         `json:"updated_at"`
}

// ProductInput represents a product before pricing
type ProductInput struct {
    ID           string                 `json:"id"`
    Name         string                 `json:"name"`
    Category     string                 `json:"category"`
    Cost         float64                `json:"cost"`
    BasePrice    float64                `json:"base_price"`
    DemandUnits  float64                `json:"demand_units"`
    Metadata     map[string]interface{} `json:"metadata,omitempty"`
}

// ProductOutput represents a product after pricing
type ProductOutput struct {
    ID              string  `json:"id"`
    Name            string  `json:"name"`
    Category        string  `json:"category"`
    BasePrice       float64 `json:"base_price"`
    FinalPrice      float64 `json:"final_price"`
    PriceChangePct  float64 `json:"price_change_pct"`
    Cost            float64 `json:"cost"`
    Margin          float64 `json:"margin"`
    MarginPct       float64 `json:"margin_pct"`
    DemandUnits     float64 `json:"demand_units"`
    ExpectedRevenue float64 `json:"expected_revenue"`
    RulesApplied    []string `json:"rules_applied"`
}

// DecisionExplanation explains why a particular price was applied
type DecisionExplanation struct {
    RuleID             string                 `json:"rule_id"`
    RuleName           string                 `json:"rule_name"`
    ConditionsMatched  []string               `json:"conditions_matched"`
    ActionsApplied     []string               `json:"actions_applied"`
    ProductID          string                 `json:"product_id"`
    OriginalPrice      float64                `json:"original_price"`
    NewPrice           float64                `json:"new_price"`
}

// SimulationResult is the output of a scenario run
type SimulationResult struct {
    ScenarioID        string                `json:"scenario_id"`
    GeneratedRevenue  float64               `json:"generated_revenue"`
    BaseRevenue       float64               `json:"base_revenue"`
    RevenueLiftPct    float64               `json:"revenue_lift_pct"`
    SimulatedUnits    float64               `json:"simulated_units"`
    PricePerUnitAvg   float64               `json:"price_per_unit_avg"`
    ElasticityApplied bool                  `json:"elasticity_applied"`
    RulesApplied      []string              `json:"rules_applied"`
    Explanation       []DecisionExplanation `json:"explanation"`
    ConfidenceScore   float64               `json:"confidence_score"`
    LatencyMs         float64               `json:"latency_ms"`
}

// ElasticityModel represents a trained price elasticity model
type ElasticityModel struct {
    ID                  string    `json:"id"`
    ProductID           string    `json:"product_id"`
    PriceElasticity     float64   `json:"price_elasticity"`
    Intercept           float64   `json:"intercept"`
    R2Score             float64   `json:"r2_score"`
    TrainingDataPoints  int       `json:"training_data_points"`
    LastTrained         time.Time `json:"last_trained"`
    ModelType           string    `json:"model_type"`
}

// ScenarioInput represents a pricing scenario to simulate
type ScenarioInput struct {
    ID               string                 `json:"id"`
    Name             string                 `json:"name"`
    Description      *string                `json:"description,omitempty"`
    RulesToApply     []string               `json:"rules_to_apply,omitempty"`
    PriceOverrides   map[string]float64     `json:"price_overrides,omitempty"`
    ElasticityModelID *string               `json:"elasticity_model_id,omitempty"`
    ScenarioMetadata map[string]interface{} `json:"scenario_metadata,omitempty"`
}

// ScenarioComparison compares multiple scenario results
type ScenarioComparison struct {
    ID           string              `json:"id"`
    ComparisonName string             `json:"comparison_name"`
    Scenarios    []SimulationResult  `json:"scenarios"`
    WinnerID     *string             `json:"winner_id,omitempty"`
    Recommendation string            `json:"recommendation"`
    CreatedAt    time.Time           `json:"created_at"`
}