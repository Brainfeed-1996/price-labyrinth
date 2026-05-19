import axios from 'axios'
import type { PricingRule, ElasticityModel, ScenarioInput, SimulationResult, ScenarioComparison, AuditLog, Product } from '../types'

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' },
})

export const rulesApi = {
  list: (params?: { enabled_only?: boolean; scope?: string }) =>
    api.get<PricingRule[]>('/rules', { params }),
  get: (id: string) => api.get<PricingRule>(`/rules/${id}`),
  create: (rule: Partial<PricingRule>) =>
    api.post<PricingRule>('/rules', rule),
  update: (id: string, rule: Partial<PricingRule>) =>
    api.put<PricingRule>(`/rules/${id}`, rule),
  remove: (id: string) =>
    api.delete(`/rules/${id}`),
  enable:  (id: string) => api.post(`/rules/${id}/enable`),
  disable: (id: string) => api.post(`/rules/${id}/disable`),
}

export const scenariosApi = {
  run: (data: ScenarioInput & { products: Product[] }) =>
    api.post<SimulationResult>('/scenarios/run', data),
  compare: (data: { scenarios: ScenarioInput[]; products: Product[]; comparison_name?: string }) =>
    api.post<ScenarioComparison>('/scenarios/compare', data),
}

export const elasticityApi = {
  train:   (data: { product_id: string; prices: number[]; demands: number[]; model_type?: string }) =>
    api.post<ElasticityModel>('/elasticity/train', data),
  list:    () => api.get<ElasticityModel[]>('/elasticity/models'),
  get:     (id: string) => api.get<ElasticityModel>(`/elasticity/models/${id}`),
  remove:  (id: string) => api.delete(`/elasticity/models/${id}`),
}

export const comparisonsApi = {
  create: (data: { scenarios: ScenarioInput[]; comparison_name: string }) =>
    api.post<ScenarioComparison>('/comparisons', data),
  list:   () => api.get<ScenarioComparison[]>('/comparisons'),
  get:    (id: string) => api.get<ScenarioComparison>(`/comparisons/${id}`),
  remove: (id: string) => api.delete(`/comparisons/${id}`),
}

export const auditApi = {
  list:        (params?: { rule_id?: string; action?: string; actor?: string; limit?: number }) =>
    api.get<AuditLog[]>('/audit/logs', { params }),
  byRule:      (ruleId: string) => api.get<AuditLog[]>(`/audit/logs/rule/${ruleId}`),
  create:      (data: { rule_id: string; action: string; actor?: string; changes?: Record<string, any>; previous_version?: number }) =>
    api.post('/audit/log', data),
}

export const productsApi = {
  list: () => api.get<Product[]>('/products'),
  get: (id: string) => api.get<Product>(`/products/${id}`),
}