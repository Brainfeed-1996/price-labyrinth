import { useState, useEffect } from 'react'
import { rulesApi } from '../services/api'
import type { PricingRule } from '../types'

export const useRules = (params?: { enabled_only?: boolean; scope?: string }) => {
  const [rules, setRules] = useState<PricingRule[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const fetchRules = async () => {
    setLoading(true)
    setError(null)
    try {
      const response = await rulesApi.list(params)
      setRules(response.data)
    } catch (err: any) {
      setError(err.message || 'Failed to fetch rules')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchRules()
  }, [params?.enabled_only, params?.scope])

  const refetch = () => fetchRules()

  return { rules, loading, error, refetch }
}