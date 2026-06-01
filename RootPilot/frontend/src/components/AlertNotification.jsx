import React, { useEffect } from 'react';
import { motion } from 'framer-motion';
import { AlertTriangle, AlertCircle, Info } from 'lucide-react';

function AlertNotification({ alert }) {
  const getIcon = (severity) => {
    switch (severity?.toUpperCase()) {
      case 'CRITICAL':
        return <AlertTriangle size={20} className="text-red-400" />;
      case 'HIGH':
        return <AlertCircle size={20} className="text-orange-400" />;
      default:
        return <Info size={20} className="text-blue-400" />;
    }
  };

  const getColors = (severity) => {
    switch (severity?.toUpperCase()) {
      case 'CRITICAL':
        return 'bg-red-900/50 border-red-500/50 text-red-100';
      case 'HIGH':
        return 'bg-orange-900/50 border-orange-500/50 text-orange-100';
      default:
        return 'bg-blue-900/50 border-blue-500/50 text-blue-100';
    }
  };

  return (
    <motion.div
      initial={{ x: -400, opacity: 0 }}
      animate={{ x: 0, opacity: 1 }}
      exit={{ x: -400, opacity: 0 }}
      className={`border rounded-lg p-4 flex items-start gap-4 ${getColors(alert.severity)} ${
        alert.severity === 'CRITICAL' ? 'glow-critical' : ''
      }`}
    >
      <div className="flex-shrink-0 mt-0.5">
        {getIcon(alert.severity)}
      </div>

      <div className="flex-1">
        <h4 className="font-semibold text-sm">{alert.title}</h4>
        <p className="text-sm mt-1 opacity-90">{alert.message}</p>
        <p className="text-xs opacity-75 mt-2">
          {new Date(alert.timestamp).toLocaleTimeString()}
        </p>
      </div>

      <motion.button
        whileHover={{ scale: 1.1 }}
        whileTap={{ scale: 0.95 }}
        className="flex-shrink-0 text-2xl opacity-60 hover:opacity-100 transition-opacity"
      >
        ×
      </motion.button>
    </motion.div>
  );
}

export default AlertNotification;
