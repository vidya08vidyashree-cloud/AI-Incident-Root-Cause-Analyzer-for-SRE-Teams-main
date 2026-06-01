import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { AlertCircle, ChevronRight } from 'lucide-react';
import { formatRelativeTime } from '../utils/helpers';

function IncidentsFeed({ incidents, onSelectIncident }) {
  return (
    <motion.div
      initial={{ opacity: 0, x: 20 }}
      animate={{ opacity: 1, x: 0 }}
      className="bg-dark-card/50 backdrop-blur-md border border-dark-border rounded-xl overflow-hidden flex flex-col h-[500px]"
    >
      <div className="p-6 border-b border-dark-border">
        <h3 className="text-lg font-semibold flex items-center gap-2">
          <AlertCircle size={20} className="text-accent-red" />
          Active Infrastructure Incidents
        </h3>
        <p className="text-sm text-gray-400 mt-1">
          {incidents.length === 0
            ? 'No active incidents'
            : `${incidents.length} active infrastructure incident${incidents.length === 1 ? '' : 's'}`}
        </p>
      </div>

      <div className="flex-1 overflow-y-auto">
        <AnimatePresence>
          {incidents.length === 0 ? (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="p-6 text-center text-gray-400"
            >
              <div className="text-4xl mb-2">✅</div>
              <p>No active incidents</p>
              <p className="text-sm mt-2">All systems operational</p>
            </motion.div>
          ) : (
            incidents.map((incident, index) => (
              <motion.button
                key={incident.id}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: -10 }}
                transition={{ delay: index * 0.05 }}
                onClick={() => onSelectIncident(incident)}
                className="w-full p-4 border-b border-dark-border hover:bg-dark-bg/50 transition-colors text-left group"
              >
                <div className="flex items-start gap-3">
                  <div className={`w-2 h-2 rounded-full mt-1.5 flex-shrink-0 ${
                    incident.severity === 'CRITICAL'
                      ? 'bg-red-500 animate-pulse'
                      : incident.severity === 'HIGH'
                      ? 'bg-orange-500'
                      : 'bg-yellow-500'
                  }`} />
                  
                  <div className="flex-1 min-w-0">
                    <h4 className="font-semibold text-sm text-white group-hover:text-accent-blue transition-colors truncate">
                      {incident.title}
                    </h4>
                    <p className="text-xs text-gray-400 mt-1 line-clamp-2">
                      {incident.count > 1
                        ? `${incident.count} related errors correlated into a single incident cluster.`
                        : incident.description}
                    </p>
                    <div className="flex items-center gap-2 mt-2">
                      <span className={`text-xs px-2 py-1 rounded-full ${
                        incident.severity === 'CRITICAL'
                          ? 'bg-red-900/50 text-red-300'
                          : incident.severity === 'HIGH'
                          ? 'bg-orange-900/50 text-orange-300'
                          : 'bg-yellow-900/50 text-yellow-300'
                      }`}>
                        {incident.severity}
                      </span>
                      <span className="text-xs text-gray-500">
                        {formatRelativeTime(incident.timestamp)}
                      </span>
                    </div>
                  </div>

                  <ChevronRight size={18} className="text-gray-600 group-hover:text-accent-blue transition-colors flex-shrink-0 mt-1" />
                </div>
              </motion.button>
            ))
          )}
        </AnimatePresence>
      </div>
    </motion.div>
  );
}

export default IncidentsFeed;
