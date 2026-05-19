import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import { motion } from 'framer-motion'
import type { SimulationResult } from '../types'

interface ScenarioComparisonChartProps {
  scenarios: SimulationResult[]
}

export const ScenarioComparisonChart = ({ scenarios }: ScenarioComparisonChartProps) => {
  const chartData = scenarios.map((scenario, index) => ({
    name: `Scenario ${index + 1}`,
    lift: scenario.revenue_lift_pct,
    revenue: scenario.generated_revenue,
  }))

  const bestScenario = scenarios.reduce((best, current) => 
    current.revenue_lift_pct > best.revenue_lift_pct ? current : best
  )

  return (
    <motion.div
      className="glass-card p-6"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
    >
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-brilliant-white">Revenue Lift Comparison</h3>
        <div className="text-sm text-neon">
          Best: Scenario {scenarios.indexOf(bestScenario) + 1} ({bestScenario.revenue_lift_pct.toFixed(1)}%)
        </div>
      </div>
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={chartData}>
            <defs>
              <linearGradient id="barGradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#06B6D4" />
                <stop offset="100%" stopColor="#8B5CF6" />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(148, 163, 184, 0.1)" />
            <XAxis dataKey="name" stroke="#94A3B8" />
            <YAxis stroke="#94A3B8" />
            <Tooltip 
              contentStyle={{ 
                backgroundColor: 'rgba(14, 11, 30, 0.9)', 
                border: '1px solid rgba(255,255,255,0.1)',
                borderRadius: '8px'
              }}
              formatter={(value: number) => [`${value.toFixed(2)}%`, 'Revenue Lift']}
            />
            <Bar 
              dataKey="lift" 
              fill="url(#barGradient)"
              radius={[4, 4, 0, 0]}
            />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </motion.div>
  )
}