import { motion } from 'framer-motion'
import { CheckCircle, Clock } from 'lucide-react'
import type { SimulationResult } from '../types'

interface DecisionExplanationProps {
  result: SimulationResult
}

export const DecisionExplanation = ({ result }: DecisionExplanationProps) => {
  return (
    <motion.div
      className="glass-card p-6"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
    >
      <h3 className="text-lg font-semibold text-brilliant-white mb-4">Decision Explanation</h3>
      
      <div className="space-y-4">
        <div className="flex items-center gap-3 text-sm">
          <CheckCircle className="w-4 h-4 text-neon" />
          <span className="text-silver">Rules Applied:</span>
          <span className="text-brilliant-white">{result.rules_applied.length}</span>
        </div>
        
        <div className="flex items-center gap-3 text-sm">
          <Clock className="w-4 h-4 text-silver" />
          <span className="text-silver">Latency:</span>
          <span className="text-brilliant-white">{result.latency_ms}ms</span>
        </div>

        {result.explanation && result.explanation.length > 0 && (
          <div className="mt-4 space-y-2">
            <p className="text-silver text-sm font-medium">Breakdown:</p>
            {result.explanation.map((exp: any, index: number) => (
              <div key={index} className="p-3 rounded-lg bg-white/[0.03] border border-white/[0.06]">
                <p className="text-sm text-brilliant-white">{exp.description || JSON.stringify(exp)}</p>
              </div>
            ))}
          </div>
        )}
      </div>
    </motion.div>
  )
}