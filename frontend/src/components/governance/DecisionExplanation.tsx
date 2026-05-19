import { motion } from 'framer-motion'
import { Info } from 'lucide-react'
import type { SimulationResult } from '../../types'

interface GovernanceDecisionExplanationProps {
  result: SimulationResult
}

export const GovernanceDecisionExplanation = ({ result }: GovernanceDecisionExplanationProps) => {
  return (
    <motion.div
      className="glass-card p-6"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
    >
      <div className="flex items-center gap-2 mb-4">
        <Info className="w-5 h-5 text-neon" />
        <h3 className="text-lg font-semibold text-brilliant-white">Governance Explanation</h3>
      </div>
      
      <div className="space-y-4">
        <div className="p-4 rounded-xl bg-white/[0.03] border border-white/[0.06]">
          <p className="text-sm text-brilliant-white mb-2">Price Decision Rationale</p>
          <p className="text-silver text-sm">
            The pricing decision was made based on {result.rules_applied.length} active rules
            {result.elasticity_applied && ' with elasticity model applied'}.
          </p>
        </div>

        {result.explanation?.map((exp: any, index: number) => (
          <div key={index} className="p-3 rounded-lg bg-white/[0.02] border-l-2 border-neon">
            <p className="text-sm text-silver">{exp.description || JSON.stringify(exp)}</p>
          </div>
        ))}

        <div className="grid grid-cols-2 gap-4 pt-4 border-t border-white/[0.06]">
          <div>
            <p className="text-xs text-silver">Confidence Score</p>
            <p className="text-xl font-bold text-brilliant-white">{(result.confidence_score * 100).toFixed(0)}%</p>
          </div>
          <div>
            <p className="text-xs text-silver">Processing Time</p>
            <p className="text-xl font-bold text-brilliant-white">{result.latency_ms}ms</p>
          </div>
        </div>
      </div>
    </motion.div>
  )
}