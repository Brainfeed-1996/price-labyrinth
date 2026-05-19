/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: { 
    extend: { 
      colors: { 
        void: '#050505', 
        deepspace: '#0E0B1E', 
        'electric-violet': '#8B5CF6',
        neon: '#06B6D4', 
        cyber: '#EC4899', 
        gold: '#F59E0B', 
        silver: '#94A3B8',
        'brilliant-white': '#F8FAFC',
        glass: 'rgba(255,255,255,0.03)' 
      }, 
      fontFamily: { 
        sans: ['Inter','sans-serif'], 
        display: ['"Plus Jakarta Sans"','sans-serif'] 
      } 
    } 
  },
  plugins: [],
}