import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { X, Zap } from 'lucide-react';

function SimulationPanel({ onSimulate, onClose }) {
  const [simulating, setSimulating] = useState(null);

  const scenarios = [
    {
      id: 'database_timeout',
      name: 'Database Timeout',
      description: 'Simulate connection pool exhaustion',
      icon: '🗄️',
      color: 'from-red-600/20 to-red-900/20 border-red-500/30',
    },
    {
      id: 'memory_leak',
      name: 'Memory Leak',
      description: 'Simulated OOM condition',
      icon: '💾',
      color: 'from-purple-600/20 to-purple-900/20 border-purple-500/30',
    },
    {
      id: 'api_failure',
      name: 'API Failure',
      description: 'Service returns 500 errors',
      icon: '🔴',
      color: 'from-red-600/20 to-red-900/20 border-red-500/30',
    },
    {
      id: 'high_cpu_usage',
      name: 'CPU Spike',
      description: 'CPU usage exceeds 90%',
      icon: '🔥',
      color: 'from-orange-600/20 to-orange-900/20 border-orange-500/30',
    },
    {
      id: 'network_latency_spike',
      name: 'Network Latency',
      description: 'Network packet loss detected',
      icon: '📡',
      color: 'from-blue-600/20 to-blue-900/20 border-blue-500/30',
    },
    {
      id: 'deployment_issue',
      name: 'Deployment Failure',
      description: 'Rollout causes cascading failures',
      icon: '📦',
      color: 'from-yellow-600/20 to-yellow-900/20 border-yellow-500/30',
    },
  ];

  const handleSimulate = async (type) => {
    setSimulating(type);
    await onSimulate(type);
    setTimeout(() => setSimulating(null), 1000);
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: 20 }}
      className="bg-dark-card/50 backdrop-blur-md border border-dark-border rounded-xl p-6 mb-6"
    >
      <div className="flex justify-between items-center mb-6">
        <div className="flex items-center gap-3">
          <Zap className="text-accent-purple" size={24} />
          <div>
            <h3 className="text-lg font-semibold">Incident Simulator</h3>
            <p className="text-sm text-gray-400">Simulate infrastructure incidents for testing</p>
          </div>
        </div>
        <button
          type="button"
          onClick={onClose}
          className="p-2 hover:bg-dark-border rounded-lg transition-colors"
        >
          <X size={20} />
        </button>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
        {scenarios.map(scenario => (
          <motion.button
            type="button"
            key={scenario.id}
            onClick={() => handleSimulate(scenario.id)}
            disabled={simulating !== null}
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            className={`bg-gradient-to-br ${scenario.color} border rounded-lg p-4 text-left transition-all hover:shadow-lg disabled:opacity-50 group`}
          >
            <div className="text-2xl mb-2">{scenario.icon}</div>
            <h4 className="font-semibold text-sm">{scenario.name}</h4>
            <p className="text-xs text-gray-400 mt-1">{scenario.description}</p>
            
            {simulating === scenario.id && (
              <motion.div
                className="mt-3"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
              >
                <div className="flex items-center gap-2 text-xs text-accent-blue">
                  <div className="w-3 h-3 bg-accent-blue rounded-full animate-pulse"></div>
                  Simulating...
                </div>
              </motion.div>
            )}
          </motion.button>
        ))}
      </div>

      <div className="mt-6 p-4 bg-dark-bg/50 border border-dark-border rounded-lg">
        <p className="text-xs text-gray-400">
          💡 <strong>Tip:</strong> Use these scenarios to test incident detection and response workflows. Select any scenario to generate a realistic incident with metrics and logs.
        </p>
      </div>
    </motion.div>
  );
}

export default SimulationPanel;
