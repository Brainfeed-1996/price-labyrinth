import { motion } from 'framer-motion'
import { CheckCircle, AlertCircle, Clock } from 'lucide-react'
import { formatDistanceToNow } from 'date-fns'
import type { AuditLog } from '../../types'
import { truncate } from '../../utils/helpers'

interface AuditTimelineProps {
  logs: AuditLog[]
}

export const AuditTimeline = ({ logs }: AuditTimelineProps) => {
  return (
    <div className="space-y-4">
      {logs.map((log, index) => (
        <motion.div
          key={log.id}
          className="glass-card p-4"
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: index * 0.05 }}
        >
          <div className="flex items-start gap-4">
            <div className={`p-2 rounded-lg ${log.resolved ? 'bg-neon/20 text-neon' : 'bg-cyber/20 text-cyber'}`}>
              {log.resolved ? <CheckCircle className="w-5 h-5" /> : <AlertCircle className="w-5 h-5" />}
            </div>
            <div className="flex-1">
              <div className="flex items-center justify-between mb-2">
                <h4 className="font-semibold text-brilliant-white">
                  {log.action} on Rule {truncate(log.rule_id, 8)}
                </h4>
                <span className="text-xs text-silver flex items-center gap-1">
                  <Clock className="w-3 h-3" />
                  {formatDistanceToNow(new Date(log.timestamp), { addSuffix: true })}
                </span>
              </div>
              <p className="text-sm text-silver">
                Actor: {log.actor || 'System'}
              </p>
              {log.changes && (
                <pre className="mt-2 p-2 rounded bg-white/[0.03] text-xs text-silver overflow-x-auto">
                  {JSON.stringify(log.changes, null, 2)}
                </pre>
              )}
            </div>
          </div>
        </motion.div>
      ))}
    </div>
  )
}