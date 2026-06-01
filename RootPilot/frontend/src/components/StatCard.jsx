import React from 'react';
import { motion } from 'framer-motion';

function StatCard({ title, value, unit, icon: Icon, color, trend, trendValue }) {
  const colorMap = {
    red: 'from-red-600/20 to-red-900/20 border-red-500/30 text-red-400',
    orange: 'from-orange-600/20 to-orange-900/20 border-orange-500/30 text-orange-400',
    blue: 'from-blue-600/20 to-blue-900/20 border-blue-500/30 text-blue-400',
    purple: 'from-purple-600/20 to-purple-900/20 border-purple-500/30 text-purple-400',
    yellow: 'from-yellow-600/20 to-yellow-900/20 border-yellow-500/30 text-yellow-400',
    green: 'from-green-600/20 to-green-900/20 border-green-500/30 text-green-400',
  };

  const trendColor = {
    up: 'text-red-400',
    down: 'text-green-400',
    stable: 'text-gray-400',
  };

  return (
    <motion.div
      whileHover={{ scale: 1.05 }}
      className={`bg-gradient-to-br ${colorMap[color]} border rounded-xl p-6 transition-all hover:shadow-lg hover:shadow-${color}-500/20`}
    >
      <div className="flex justify-between items-start mb-4">
        <div className="flex-1">
          <p className="text-gray-400 text-sm font-medium mb-1">{title}</p>
          <div className="flex items-baseline gap-2">
            <span className="text-3xl font-bold text-white">{value}</span>
            <span className="text-gray-400 text-sm">{unit}</span>
          </div>
        </div>
        <div className={`p-3 rounded-lg bg-black/30`}>
          <Icon size={24} className={`${colorMap[color].split(' ')[3]}`} />
        </div>
      </div>

      <div className={`flex items-center gap-2 text-sm ${trendColor[trend]}`}>
        <span>{trendValue}</span>
        <span className="text-gray-500">from last hour</span>
      </div>
    </motion.div>
  );
}

export default StatCard;
