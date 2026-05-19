import { motion } from 'framer-motion'
import { useState, useEffect } from 'react'
import { Shield, Filter, Clock, CheckCircle } from 'lucide-react'
import { auditApi } from '../services/api'
import type { AuditLog } from '../types'
import { formatDistanceToNow } from 'date-fns'

export const Governance = () => {
  const [logs, setLogs] = useState<AuditLog[]>([])
  const [loading, setLoading] = useState(true)
  const [actionFilter, setActionFilter] = useState('')
  const [actorFilter, setActorFilter] = useState('')

  useEffect(() => {
    loadLogs()
  }, [])

  const loadLogs = async () => {
    try {
      const res = await auditApi.list({ limit: 100 })
      setLogs(res.data)
    } catch {}
    setLoading(false)
  }

  const filtered = logs.filter((log) => {
    if (actionFilter && !log.action.toLowerCase().includes(actionFilter.toLowerCase())) return false
    if (actorFilter && !log.actor?.toLowerCase().includes(actorFilter.toLowerCase())) return false
    return true
  })

  const containerVariants = {
    hidden: { opacity: 0 },
    visible: { opacity: 1, transition: { staggerChildren: 0.05 } },
  }
  const itemVariants = {
    hidden: { opacity: 0, x: -20 },
    visible: { opacity: 1, x: 0 },
  }

  const actionColors: Record<string, string> = {
    created: 'bg-neon/20 text-neon',
    updated: 'bg-gold/20 text-gold',
    deleted: 'bg-cyber/20 text-cyber',
    enabled: 'bg-green-500/20 text-green-400',
    disabled: 'bg-silver/20 text-silver',
  }

  return (
    <div className="min-h-screen bg-void">
      <div className="scanline-overlay" />
      <motion.div
        className="p-8 space-y-8"
        variants={containerVariants}
        initial="hidden"
        animate="visible"
      >
        <motion.div variants={itemVariants}>
          <h1 className="text-3xl font-display font-bold text-brilliant-white mb-2">
            Governance & Audit
          </h1>
          <p className="text-silver">Trace all pricing decisions and rule changes</p>
        </motion.div>

        <motion.div className="flex gap-4 items-center" variants={itemVariants}>
          <div className="flex items-center gap-2">
            <Filter className="w-4 h-4 text-silver" />
            <input
              type="text"
              value={actionFilter}
              onChange={(e) => setActionFilter(e.target.value)}
              className="input-dark w-32"
              placeholder="Action..."
            />
          </div>
          <div>
            <input
              type="text"
              value={actorFilter}
              onChange={(e) => setActorFilter(e.target.value)}
              className="input-dark w-40"
              placeholder="Actor..."
            />
          </div>
          <span className="text-silver text-sm">
            Showing {filtered.length} of {logs.length}
          </span>
        </motion.div>

        {loading ? (
          <motion.div className="text-center py-12" variants={itemVariants}>
            <div className="animate-pulse text-silver">Loading audit logs...</div>
          </motion.div>
        ) : (
          <motion.div className="space-y-4" variants={containerVariants}>
            {filtered.length === 0 ? (
              <motion.div className="glass-card p-8 text-center" variants={itemVariants}>
                <Shield className="w-12 h-12 text-silver/30 mx-auto mb-4" />
                <p className="text-silver">No audit entries found.</p>
              </motion.div>
            ) : (
              filtered.map((log) => (
                <motion.div
                  key={log.id}
                  className="glass-card p-5 relative"
                  variants={itemVariants}
                  whileHover={{ x: 4 }}
                >
                  <div className="flex items-start gap-4">
                    <div className="relative">
                      <div className="w-10 h-10 rounded-full bg-white/[0.06] flex items-center justify-center">
                        {['created', 'enabled'].includes(log.action) ? (
                          <CheckCircle className="w-5 h-5 text-neon" />
                        ) : (
                          <Clock className="w-5 h-5 text-silver" />
                        )}
                      </div>
                      {log !== filtered[filtered.length - 1] && (
                        <div className="absolute left-1/2 top-10 w-px h-10 bg-white/[0.06] -translate-x-1/2" />
                      )}
                    </div>
                    <div className="flex-1">
                      <div className="flex items-center gap-3 mb-2">
                        <span className="text-brilliant-white font-semibold">{log.action}</span>
                        <span className={`text-xs px-2 py-1 rounded-full ${actionColors[log.action] || 'bg-silver/20 text-silver'}`}>
                          {log.action}
                        </span>
                      </div>
                      <div className="text-sm space-y-1">
                        <p className="text-silver">
                          <span className="text-brilliant-white">Rule:</span> {log.rule_id}
                        </p>
                        <p className="text-silver">
                          <span className="text-brilliant-white">Actor:</span> {log.actor || 'system'}
                        </p>
                        {Object.keys(log.changes || {}).length > 0 && (
                          <p className="text-silver/60 text-xs">
                            Changes:{' '}
                            <code className="text-neon">
                              {JSON.stringify(log.changes, null, 1)}
                            </code>
                          </p>
                        )}
                      </div>
                      <div className="flex items-center gap-2 mt-3 text-xs text-silver/60">
                        <Clock className="w-3 h-3" />
                        {formatDistanceToNow(new Date(log.timestamp), { addSuffix: true })}
                      </div>
                    </div>
                    <div className="text-right text-xs text-silver/40">
                      v{log.previous_version || 0}
                    </div>
                  </div>
                </motion.div>
              ))
            )}
          </motion.div>
        )}
      </motion.div>
    </div>
  )
}
