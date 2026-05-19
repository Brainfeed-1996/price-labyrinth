import { create } from 'zustand'
import { persist } from 'zustand/middleware'

type OptimisticRule = {
  enabled: boolean
  previousEnabled: boolean
}

interface RuleStore {
  optimisticRules: Record<string, OptimisticRule>
  setOptimisticToggle: (ruleId: string, enabled: boolean, previousEnabled: boolean) => void
  undoOptimisticToggle: (ruleId: string) => void
  clearOptimistic: (ruleId: string) => void
}

export const useRuleStore = create<RuleStore>()(
  persist(
    (set, get) => ({
      optimisticRules: {},
      setOptimisticToggle: (ruleId, enabled, previousEnabled) => {
        set((state) => ({
          optimisticRules: {
            ...state.optimisticRules,
            [ruleId]: { enabled, previousEnabled },
          },
        }))
      },
      undoOptimisticToggle: (ruleId) => {
        const existing = get().optimisticRules[ruleId]
        if (existing) {
          set((state) => ({
            optimisticRules: {
              ...state.optimisticRules,
              [ruleId]: {
                enabled: existing.previousEnabled,
                previousEnabled: existing.enabled,
              },
            },
          }))
        }
      },
      clearOptimistic: (ruleId) => {
        set((state) => {
          const { [ruleId]: _, ...rest } = state.optimisticRules
          return { optimisticRules: rest }
        })
      },
    }),
    { name: 'price-labyrinth-rules' }
  )
)
