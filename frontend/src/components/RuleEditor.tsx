import { useState } from 'react'
import { motion } from 'framer-motion'
import { X, Save, Plus, Trash2 } from 'lucide-react'
import type { PricingRule, RuleCondition, RuleAction } from '../types'
import { rulesApi } from '../services/api'

interface RuleEditorProps {
  rule?: PricingRule
  onClose: () => void
  onSave: () => void
}

const conditionOperators = ['eq', 'ne', 'gt', 'gte', 'lt', 'lte', 'in', 'contains', 'between']
const actionTypes = ['set_price', 'multiply', 'add', 'apply_discount', 'set_margin']

export const RuleEditor = ({ rule, onClose, onSave }: RuleEditorProps) => {
  const [formData, setFormData] = useState<Partial<PricingRule>>(
    rule || {
      name: '',
      description: '',
      conditions: [],
      actions: [],
      priority: 0,
      enabled: true,
      scope: 'default',
    }
  )
  const [saving, setSaving] = useState(false)

  const addCondition = () => {
    setFormData({
      ...formData,
      conditions: [...(formData.conditions || []), { field: '', operator: 'eq', value: '' }],
    })
  }

  const addAction = () => {
    setFormData({
      ...formData,
      actions: [...(formData.actions || []), { action_type: 'set_price', value: 0 }],
    })
  }

  const updateCondition = (index: number, field: keyof RuleCondition, value: any) => {
    const conditions = [...(formData.conditions || [])]
    conditions[index] = { ...conditions[index], [field]: value }
    setFormData({ ...formData, conditions })
  }

  const updateAction = (index: number, field: keyof RuleAction, value: any) => {
    const actions = [...(formData.actions || [])]
    actions[index] = { ...actions[index], [field]: value }
    setFormData({ ...formData, actions })
  }

  const removeCondition = (index: number) => {
    const conditions = [...(formData.conditions || [])]
    conditions.splice(index, 1)
    setFormData({ ...formData, conditions })
  }

  const removeAction = (index: number) => {
    const actions = [...(formData.actions || [])]
    actions.splice(index, 1)
    setFormData({ ...formData, actions })
  }

  const handleSubmit = async () => {
    setSaving(true)
    try {
      if (rule?.id) {
        await rulesApi.update(rule.id, formData)
      } else {
        await rulesApi.create(formData)
      }
      onSave()
    } catch (err) {
      console.error('Failed to save rule:', err)
    } finally {
      setSaving(false)
    }
  }

  return (
    <motion.div
      className="fixed inset-0 z-50 flex items-center justify-center p-4"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
    >
      <div className="absolute inset-0 bg-black/50" onClick={onClose} />
      
      <motion.div
        className="glass-card w-full max-w-2xl relative z-10 max-h-[90vh] overflow-y-auto"
        initial={{ scale: 0.9, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
      >
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-xl font-bold text-brilliant-white">
            {rule ? 'Edit Rule' : 'Create Rule'}
          </h2>
          <button
            onClick={onClose}
            className="p-2 rounded-lg hover:bg-white/[0.06] transition-colors"
          >
            <X className="w-5 h-5 text-silver" />
          </button>
        </div>

        <div className="space-y-6">
          <div>
            <label className="block text-sm font-medium text-silver mb-2">Name</label>
            <input
              type="text"
              value={formData.name || ''}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              className="input-dark"
              placeholder="Rule name"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-silver mb-2">Description</label>
            <textarea
              value={formData.description || ''}
              onChange={(e) => setFormData({ ...formData, description: e.target.value })}
              className="input-dark"
              placeholder="Rule description"
              rows={2}
            />
          </div>

          <div>
            <div className="flex items-center justify-between mb-3">
              <label className="text-sm font-medium text-silver">Conditions</label>
              <button
                onClick={addCondition}
                className="px-3 py-1 rounded-lg bg-neon/20 text-neon hover:bg-neon/30 transition-colors text-sm"
              >
                <Plus className="w-4 h-4 inline mr-1" />
                Add
              </button>
            </div>
            
            {formData.conditions?.map((condition, index) => (
              <motion.div
                key={index}
                className="p-4 rounded-xl bg-white/[0.03] border border-white/[0.06] mb-2"
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
              >
                <div className="grid grid-cols-3 gap-2">
                  <input
                    type="text"
                    value={condition.field}
                    onChange={(e) => updateCondition(index, 'field', e.target.value)}
                    className="input-dark text-sm"
                    placeholder="Field"
                  />
                  <select
                    value={condition.operator}
                    onChange={(e) => updateCondition(index, 'operator', e.target.value)}
                    className="input-dark text-sm"
                  >
                    {conditionOperators.map(op => (
                      <option key={op} value={op}>{op}</option>
                    ))}
                  </select>
                  <input
                    type="text"
                    value={condition.value}
                    onChange={(e) => updateCondition(index, 'value', e.target.value)}
                    className="input-dark text-sm"
                    placeholder="Value"
                  />
                </div>
                <button
                  onClick={() => removeCondition(index)}
                  className="mt-2 text-cyber hover:text-cyber/80"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </motion.div>
            ))}
          </div>

          <div>
            <div className="flex items-center justify-between mb-3">
              <label className="text-sm font-medium text-silver">Actions</label>
              <button
                onClick={addAction}
                className="px-3 py-1 rounded-lg bg-neon/20 text-neon hover:bg-neon/30 transition-colors text-sm"
              >
                <Plus className="w-4 h-4 inline mr-1" />
                Add
              </button>
            </div>
            
            {formData.actions?.map((action, index) => (
              <motion.div
                key={index}
                className="p-4 rounded-xl bg-white/[0.03] border border-white/[0.06] mb-2"
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
              >
                <div className="grid grid-cols-2 gap-2">
                  <select
                    value={action.action_type}
                    onChange={(e) => updateAction(index, 'action_type', e.target.value)}
                    className="input-dark text-sm"
                  >
                    {actionTypes.map(type => (
                      <option key={type} value={type}>{type}</option>
                    ))}
                  </select>
                  <input
                    type="number"
                    value={action.value}
                    onChange={(e) => updateAction(index, 'value', parseFloat(e.target.value))}
                    className="input-dark text-sm"
                    placeholder="Value"
                  />
                </div>
                <button
                  onClick={() => removeAction(index)}
                  className="mt-2 text-cyber hover:text-cyber/80"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </motion.div>
            ))}
          </div>

          <div className="flex justify-end gap-3 pt-4 border-t border-white/[0.06]">
            <button
              onClick={onClose}
              className="px-4 py-2 rounded-xl border border-white/[0.1] text-silver hover:text-brilliant-white transition-colors"
            >
              Cancel
            </button>
            <button
              onClick={handleSubmit}
              disabled={saving}
              className="btn-primary disabled:opacity-50"
            >
              <Save className="w-4 h-4 inline mr-2" />
              {saving ? 'Saving...' : 'Save'}
            </button>
          </div>
        </div>
      </motion.div>
    </motion.div>
  )
}