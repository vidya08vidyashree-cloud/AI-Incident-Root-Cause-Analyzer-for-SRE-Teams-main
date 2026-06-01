import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { X, Check, AlertCircle, Zap, TrendingUp } from 'lucide-react';

function IncidentModal({ incident, onClose, onResolve }) {
  const [activeTab, setActiveTab] = useState('overview');

  const tabs = ['overview', 'timeline', 'logs'];

  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        onClick={onClose}
        className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-center justify-center"
      >
        <motion.div
          initial={{ scale: 0.95, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          exit={{ scale: 0.95, opacity: 0 }}
          onClick={e => e.stopPropagation()}
          className="bg-dark-card border border-dark-border rounded-2xl max-w-3xl w-full mx-4 max-h-[80vh] overflow-auto shadow-2xl"
        >
          {/* Header */}
          <div className="sticky top-0 bg-dark-card border-b border-dark-border p-6 flex justify-between items-start">
            <div className="flex-1">
              <div className="flex items-center gap-3 mb-2">
                <div className={`w-3 h-3 rounded-full ${
                  incident.severity === 'CRITICAL'
                    ? 'bg-red-500 animate-pulse'
                    : incident.severity === 'HIGH'
                    ? 'bg-orange-500'
                    : 'bg-yellow-500'
                }`} />
                <span className={`text-sm font-semibold px-3 py-1 rounded-full ${
                  incident.severity === 'CRITICAL'
                    ? 'bg-red-900/50 text-red-300'
                    : incident.severity === 'HIGH'
                    ? 'bg-orange-900/50 text-orange-300'
                    : 'bg-yellow-900/50 text-yellow-300'
                }`}>
                  {incident.severity}
                </span>
              </div>
              <h2 className="text-2xl font-bold">{incident.title}</h2>
              <p className="text-gray-400 mt-2">{incident.description}</p>
            </div>
            <button
              type="button"
              onClick={onClose}
              className="p-2 hover:bg-dark-border rounded-lg transition-colors"
            >
              <X size={20} />
            </button>
          </div>

          {/* Tabs */}
          <div className="sticky top-20 bg-dark-card border-b border-dark-border flex">
            {tabs.map(tab => (
              <button
                type="button"
                key={tab}
                onClick={() => setActiveTab(tab)}
                className={`px-6 py-3 border-b-2 transition-colors capitalize ${
                  activeTab === tab
                    ? 'border-accent-blue text-accent-blue'
                    : 'border-transparent text-gray-400 hover:text-white'
                }`}
              >
                {tab}
              </button>
            ))}
          </div>

          {/* Content */}
          <div className="p-6 space-y-6">
            {activeTab === 'overview' && (
              <div className="space-y-6">
                {/* Incident Details */}
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="text-sm text-gray-400 block mb-2">Incident ID</label>
                    <p className="font-mono text-sm">{incident.id}</p>
                  </div>
                  <div>
                    <label className="text-sm text-gray-400 block mb-2">Detection Method</label>
                    <p className="text-sm">{incident.detection_method}</p>
                  </div>
                </div>

                {/* Affected Services */}
                <div>
                  <label className="text-sm text-gray-400 block mb-3">Affected Services</label>
                  <div className="flex flex-wrap gap-2">
                    {incident.affected_services?.map(service => (
                      <span
                        key={service}
                        className="px-3 py-1 bg-accent-blue/20 border border-accent-blue/50 rounded-lg text-sm"
                      >
                        {service}
                      </span>
                    ))}
                  </div>
                </div>

                {/* Metrics */}
                {incident.metrics && (
                  <div>
                    <label className="text-sm text-gray-400 block mb-3">Current Metrics</label>
                    <div className="grid grid-cols-2 gap-4">
                      {Object.entries(incident.metrics).map(([key, value]) => (
                        <div key={key} className="bg-dark-bg/50 p-3 rounded-lg">
                          <p className="text-xs text-gray-400 capitalize mb-1">{key.replace('_', ' ')}</p>
                          <p className="text-lg font-semibold">{value}{key === 'latency' ? 'ms' : '%'}</p>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}


            {activeTab === 'timeline' && (
              <div className="space-y-3">
                {incident.logs?.map((log, idx) => (
                  <div key={idx} className="flex gap-3 p-3 bg-dark-bg/50 rounded-lg">
                    <div className="text-accent-blue font-semibold text-sm">→</div>
                    <p className="text-sm text-gray-300">{log}</p>
                  </div>
                ))}
              </div>
            )}

            {activeTab === 'logs' && (
              <div className="space-y-2 font-mono text-xs">
                {incident.logs?.map((log, idx) => (
                  <div key={idx} className="p-2 bg-black/30 rounded text-gray-300 border-l-2 border-dark-border">
                    <span className="text-gray-600">[{idx}]</span> {log}
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Footer */}
          <div className="border-t border-dark-border p-6 flex gap-3">
            <button
              type="button"
              onClick={() => onResolve(incident)}
              className="flex-1 px-4 py-2 bg-accent-green/20 border border-accent-green/50 text-accent-green rounded-lg hover:bg-accent-green/30 transition-colors font-medium flex items-center justify-center gap-2"
            >
              <Check size={16} />
              Resolve Incident
            </button>
            <button
              type="button"
              onClick={onClose}
              className="flex-1 px-4 py-2 bg-dark-border text-gray-300 rounded-lg hover:bg-dark-border/80 transition-colors font-medium"
            >
              Close
            </button>
          </div>
        </motion.div>
      </motion.div>
    </AnimatePresence>
  );
}

export default IncidentModal;
