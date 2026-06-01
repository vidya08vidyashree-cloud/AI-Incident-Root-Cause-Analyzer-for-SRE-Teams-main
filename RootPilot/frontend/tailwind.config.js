module.exports = {
  content: [
    "./index.html",
    "./src/**/*.{js,jsx}",
  ],
  theme: {
    extend: {
      colors: {
        "dark-bg": "#0f1419",
        "dark-card": "#1a1f2e",
        "dark-border": "#2d3748",
        "accent-blue": "#3b82f6",
        "accent-purple": "#8b5cf6",
        "accent-red": "#ef4444",
        "accent-orange": "#f97316",
        "accent-green": "#10b981"
      },
      animation: {
        pulse: "pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite",
        "pulse-glow": "pulse-glow 3s ease-in-out infinite",
        "spin-slow": "spin 3s linear infinite",
        "slide-in": "slide-in 0.3s ease-out"
      },
      keyframes: {
        "pulse-glow": {
          "0%, 100%": { opacity: "1", boxShadow: "0 0 0 0 rgba(239, 68, 68, 0.7)" },
          "50%": { boxShadow: "0 0 0 10px rgba(239, 68, 68, 0)" }
        },
        "slide-in": {
          "0%": { transform: "translateY(20px)", opacity: "0" },
          "100%": { transform: "translateY(0)", opacity: "1" }
        }
      },
      backdropBlur: {
        xs: "2px"
      }
    }
  },
  plugins: []
}
