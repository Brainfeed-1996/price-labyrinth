import { useState, useEffect } from 'react'
import { comparisonsApi } from '../services/api'
import type { SimulationResult, ScenarioComparison } from '../types'

export const useScenarios = () => {
  const [scenarios, setScenarios] = useState<SimulationResult[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const fetchScenarios = async () => {
    setLoading(true)
    setError(null)
    try {
      const comparisons = await comparisonsApi.list()
      const allScenarios = comparisons.data.flatMap(c => c.scenarios)
      setScenarios(allScenarios)
    } catch (err: any) {
      setError(err.message || 'Failed to fetch scenarios')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchScenarios()
  }, [])

  return { scenarios, loading, error, refetch: fetchScenarios }
}

export const useScenario = (id: string) => {
  const [scenario, setScenario] = useState<ScenarioComparison | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const fetchScenario = async () => {
      if (!id) return
      setLoading(true)
      setError(null)
      try {
        const response = await comparisonsApi.get(id)
        setScenario(response.data)
      } catch (err: any) {
        setError(err.message || 'Failed to fetch scenario')
      } finally {
        setLoading(false)
      }
    }
    fetchScenario()
  }, [id])

  return { scenario, loading, error }
}