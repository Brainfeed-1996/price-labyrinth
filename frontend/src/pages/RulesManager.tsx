import { motion, AnimatePresence } from 'framer-motion'
import { useState } from 'react'
import { Plus, Edit, Trash2, Power, PowerOff, AlertCircle } from 'lucide-react'
import { useRules } from '../hooks/useRules'
import { rulesApi } from '../services/api'
import { RuleEditor } from '../components/RuleEditor'
import { useRuleStore } from '../store/useStore'
import { formatDistanceToNow } from 'date-fns'
import type { PricingRule } from '../types'
import { truncate } from '../utils/helpers'

export const RulesManager = () => {
  const { rules, loading, error, refetch } = useRules()
  const [showEditor, setShowEditor] = useState(false)
  const [editingRule, setEditingRule] = useState<PricingRule | null>(null)
  const [togglingId, setTogglingId] = useState<string | null>(null)
  const [deletingId, setDeletingId] = useState<string | null>(null)

  const setOptimisticToggle = useRuleStore((s) => s.setOptimisticToggle)
  const undoOptimisticToggle = useRuleStore((s) => s.undoOptimisticToggle)
  const optimisticRules = useRuleStore((s) => s.optimisticRules)

  const handleToggle = async (rule: PricingRule) => {
    const ruleId = rule.id
    const previousEnabled = optimisticRules[ruleId]?.enabled ?? rule.enabled
    const newEnabled = !previousEnabled

    setOptimisticToggle(ruleId, newEnabled, previousEnabled)
    setTogglingId(ruleId)

    try {
      if (newEnabled) {
        await rulesApi.enable(ruleId)
      } else {
        await rulesApi.disable(ruleId)
      }
      await refetch()
    } catch (err) {
      undoOptimisticToggle(ruleId)
    } finally {
      setTogglingId(null)
    }
  }

  const handleDelete = async (ruleId: string) => {
    if (!confirm('Are you sure you want to delete this rule?')) return
    setDeletingId(ruleId)
    try {
      await rulesApi.remove(ruleId)
      await refetch()
    } finally {
      setDeletingId(null)
    }
  }

  const displayRules = rules.map(rule => ({
    ...rule,
    enabled: optimisticRules[rule.id]?.enabled ?? rule.enabled
  }))

  return (
    <div className="min-h-screen bg-void">
      <div className="scanline-overlay" />
      
      <div className="p-8 space-y-8">
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-display font-bold text-brilliant-white mb-2">
                Rules Manager
              </h1>
              <p className="text-silver">Configure pricing rules and conditions</p>
            </div>
            <button
              onClick={() => setShowEditor(true)}
              className="btn-primary"
            >
              <Plus className="w-4 h-4 inline mr-2" />
              Create Rule
            </button>
          </div>
        </motion.div>

        {error && (
          <motion.div
            className="glass-card p-4 border-cyber/50"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
          >
            <div className="flex items-center gap-2 text-cyber">
              <AlertCircle className="w-5 h-5" />
              <span>{error}</span>
            </div>
          </motion.div>
        )}

        <motion.div className="glass-card overflow-hidden" variants={{ hidden: {}, visible: {} }}>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-white/[0.06]">
                  <th className="text-left p-4 text-silver font-medium">Name</th>
                  <th className="text-left p-4 text-silver font-medium">Conditions</th>
                  <th className="text-left p-4 text-silver font-medium">Actions</th>
                  <th className="text-left p-4 text-silver font-medium">Priority</th>
                  <th className="text-left p-4 text-silver font-medium">Status</th>
                  <th className="text-left p-4 text-silver font-medium">Updated</th>
                  <th className="text-right p-4 text-silver font-medium">Actions</th>
                </tr>
              </thead>
              <tbody>
                <AnimatePresence>
                  {displayRules.map((rule) => (
                    <motion.tr
                      key={rule.id}
                      className="border-b border-white/[0.06] hover:bg-white/[0.02]"
                      initial={{ opacity: 0 }}
                      animate={{ opacity: 1 }}
                      exit={{ opacity: 0 }}
                    >
                      <td className="p-4">
                        <div>
                          <p className="font-medium text-brilliant-white">{rule.name}</p>
                          <p className="text-sm text-silver">{truncate(rule.description || '', 40)}</p>
                        </div>
                      </td>
                      <td className="p-4">
                        <pre className="text-xs text-silver bg-white/[0.03] p-2 rounded max-w-xs overflow-x-auto">
                          {JSON.stringify(rule.conditions, null, 1)}
                        </pre>
                      </td>
                      <td className="p-4">
                        <pre className="text-xs text-silver bg-white/[0.03] p-2 rounded max-w-xs overflow-x-auto">
                          {JSON.stringify(rule.actions, null, 1)}
                        </pre>
                      </td>
                      <td className="p-4 text-brilliant-white">{rule.priority}</td>
                      <td className="p-4">
                        <span className={`px-2 py-1 rounded-full text-xs ${rule.enabled ? 'bg-neon/20 text-neon' : 'bg-silver/20 text-silver'}`}>
                          {rule.enabled ? 'Active' : 'Disabled'}
                        </span>
                      </td>
                      <td className="p-4 text-silver text-sm">
                        {formatDistanceToNow(new Date(rule.updated_at), { addSuffix: true })}
                      </td>
                      <td className="p-4">
                        <div className="flex items-center justify-end gap-2">
                          <button
                            onClick={() => {
                              setEditingRule(rule)
                              setShowEditor(true)
                            }}
                            className="p-2 rounded-lg hover:bg-white/[0.06] text-silver hover:text-brilliant-white transition-colors"
                          >
                            <Edit className="w-4 h-4" />
                          </button>
                          <button
                            onClick={() => handleToggle(rule)}
                            disabled={togglingId === rule.id}
                            className="p-2 rounded-lg hover:bg-white/[0.06] text-silver hover:text-neon transition-colors"
                          >
                            {rule.enabled ? <PowerOff className="w-4 h-4" /> : <Power className="w-4 h-4" />}
                          </button>
                          <button
                            onClick={() => handleDelete(rule.id)}
                            disabled={deletingId === rule.id}
                            className="p-2 rounded-lg hover:bg-cyber/20 text-silver hover:text-cyber transition-colors"
                          >
                            <Trash2 className="w-4 h-4" />
                          </button>
                        </div>
                      </td>
                    </motion.tr>
                  ))}
                </AnimatePresence>
              </tbody>
            </table>
          </div>

          {loading && (
            <div className="p-8 text-center">
              <div className="animate-pulse text-silver">Loading rules...</div>
            </div>
          )}

          {!loading && displayRules.length === 0 && (
            <div className="p-8 text-center">
              <p className="text-silver">No rules configured yet. Create your first rule!</p>
            </div>
          )}
        </motion.div>
      </div>

      <AnimatePresence>
        {showEditor && (
          <RuleEditor
            rule={editingRule || undefined}
            onClose={() => {
              setShowEditor(false)
              setEditingRule(null)
            }}
            onSave={() => {
              setShowEditor(false)
              setEditingRule(null)
              refetch()
            }}
          />
        )}
      </AnimatePresence>
    </div>
  )
}