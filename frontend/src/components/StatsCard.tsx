import { motion } from 'framer-motion'
import { ArrowUpRight, ArrowDownRight } from 'lucide-react'
import { formatPercent } from '../utils/format'
import type { ReactNode } from 'react'

interface StatsCardProps {
  title: string
  value: string | number
  icon: ReactNode
  trend?: number
  subtitle?: string
}

export const StatsCard = ({ title, value, icon, trend, subtitle }: StatsCardProps) => {
  const trendData = trend !== undefined ? formatPercent(trend) : null

  return (
    <motion.div
      className="glass-card p-6"
      whileHover={{ y: -4 }}
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
    >
      <div className="flex items-start justify-between mb-4">
        <div className="p-3 rounded-xl bg-white/[0.03] text-neon">
          {icon}
        </div>
        {trendData && (
          <div className={`flex items-center gap-1 text-sm ${trendData.positive ? 'text-neon' : 'text-cyber'}`}>
            {trendData.positive ? <ArrowUpRight className="w-4 h-4" /> : <ArrowDownRight className="w-4 h-4" />}
            {trendData.text}
          </div>
        )}
      </div>
      <div>
        <h3 className="text-silver text-sm font-medium mb-1">{title}</h3>
        <p className="text-3xl font-bold text-brilliant-white">{value}</p>
        {subtitle && <p className="text-xs text-silver mt-1">{subtitle}</p>}
      </div>
    </motion.div>
  )
}