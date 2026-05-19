export interface PricingRule {
  id: string
  name: string
  description?: string
  conditions: RuleCondition[]
  actions: RuleAction[]
  priority: number
  enabled: boolean
  scope: string
  created_at: string
  updated_at: string
  version: number
}

export interface RuleCondition {
  field: string
  operator: 'eq' | 'ne' | 'gt' | 'gte' | 'lt' | 'lte' | 'in' | 'contains' | 'between'
  value: any
  logical_group?: string
}

export interface RuleAction {
  action_type: 'set_price' | 'multiply' | 'add' | 'apply_discount' | 'set_margin'
  value: number
  product_id?: string
}

export interface ElasticityModel {
  id: string
  product_id: string
  price_elasticity: number
  intercept: number
  r2_score: number
  training_data_points: number
  last_trained: string
  model_type: string
}

export interface ScenarioInput {
  id: string
  name: string
  description?: string
  rules_to_apply?: string[]
  price_overrides?: Record<string, number>
  elasticity_model_id?: string
  scenario_metadata?: Record<string, any>
}

export interface SimulationResult {
  scenario_id: string
  generated_revenue: number
  base_revenue: number
  revenue_lift_pct: number
  simulated_units: number
  price_per_unit_avg: number
  elasticity_applied: boolean
  rules_applied: string[]
  explanation: any[]
  confidence_score: number
  latency_ms: number
}

export interface ScenarioComparison {
  id: string
  comparison_name: string
  scenarios: SimulationResult[]
  winner_id?: string
  recommendation: string
  created_at: string
}

export interface AuditLog {
  id: string
  rule_id: string
  action: string
  actor?: string
  changes?: Record<string, any>
  previous_version?: number
  timestamp: string
  resolved?: boolean
}

export interface Product {
  id: string
  name: string
  base_price: number
  category: string
}