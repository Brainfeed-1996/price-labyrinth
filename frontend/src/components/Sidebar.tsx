import { NavLink } from 'react-router-dom'
import { 
  LayoutDashboard, 
  Settings, 
  FlaskConical, 
  BarChart3, 
  Zap, 
  Shield 
} from 'lucide-react'
import { motion } from 'framer-motion'
import { useState } from 'react'

const navItems = [
  { to: '/', icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/rules', icon: Settings, label: 'Rules' },
  { to: '/simulate', icon: FlaskConical, label: 'Simulator' },
  { to: '/compare', icon: BarChart3, label: 'Compare' },
  { to: '/elasticity', icon: Zap, label: 'Elasticity' },
  { to: '/governance', icon: Shield, label: 'Governance' },
]

export const Sidebar = () => {
  const [isChatOpen, setIsChatOpen] = useState(false)

  return (
    <>
      <aside className="w-64 h-screen fixed left-0 top-0 z-40 bg-[#111827] border-r border-white/[0.06] flex flex-col">
        <motion.div 
          className="p-6 border-b border-white/[0.06]"
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <h1 className="text-2xl font-display font-bold text-transparent bg-clip-text bg-gradient-to-r from-neon to-gold">
            Price Labyrinth
          </h1>
        </motion.div>
        
        <nav className="flex-1 p-4 space-y-2">
          {navItems.map((item, index) => (
            <motion.div
              key={item.to}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: index * 0.1 }}
            >
              <NavLink
                to={item.to}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-4 py-3 rounded-xl transition-all relative overflow-hidden group ${
                    isActive 
                      ? 'text-neon bg-white/[0.06]' 
                      : 'text-silver hover:text-brilliant-white hover:bg-white/[0.03]'
                  }`
                }
              >
                {({ isActive }) => (
                  <>
                    {isActive && (
                      <motion.div
                        className="absolute left-0 top-0 bottom-0 w-1 bg-gradient-to-b from-neon to-gold rounded-r"
                        layoutId="sidebar-indicator"
                      />
                    )}
                    <item.icon className="w-5 h-5" />
                    <span className="font-medium">{item.label}</span>
                  </>
                )}
              </NavLink>
            </motion.div>
          ))}
        </nav>

        <div className="p-4 border-t border-white/[0.06]">
          <div className="glass-panel p-4 text-center">
            <p className="text-xs text-silver">Pricing Intelligence v1.0</p>
          </div>
        </div>
      </aside>

      {/* Sidebar Floater - AI Assistant Orb */}
      <motion.div
        className="fixed left-64 top-6 z-50 cursor-pointer"
        whileHover={{ scale: 1.1 }}
        whileTap={{ scale: 0.95 }}
        onClick={() => setIsChatOpen(!isChatOpen)}
      >
        <div className="w-12 h-12 rounded-full bg-gradient-to-br from-neon via-electric-violet to-cyber shadow-lg shadow-neon/50 flex items-center justify-center relative">
          <div className="absolute inset-0 rounded-full bg-gradient-to-br from-neon via-electric-violet to-cyber animate-pulse" />
          <span className="text-lg relative z-10">🤖</span>
        </div>
      </motion.div>

      {/* AI Chat Panel */}
      {isChatOpen && (
        <motion.div
          className="fixed left-64 top-24 z-50 w-80 glass-panel p-4"
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
        >
          <h3 className="font-semibold text-brilliant-white mb-4">AI Assistant</h3>
          <p className="text-silver text-sm">How can I help with your pricing strategy?</p>
        </motion.div>
      )}
    </>
  )
}