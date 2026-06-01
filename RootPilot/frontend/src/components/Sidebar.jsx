import React from 'react';
import { motion } from 'framer-motion';
import { BarChart3, AlertCircle, Activity, Settings, Zap, ServerCog, Upload } from 'lucide-react';

function Sidebar({ activeTab, onTabChange, activeIncidents = 0, criticalAlerts = 0, systemHealth = 99 }) {
  const tabs = [
    { id: 'overview', name: 'Overview', icon: BarChart3 },
    { id: 'monitoring', name: 'Monitoring', icon: ServerCog },
    { id: 'upload-project', name: 'Upload Project', icon: Upload },
    { id: 'incidents', name: 'Incidents', icon: AlertCircle },
    { id: 'metrics', name: 'Metrics', icon: Activity },
    { id: 'live-logs', name: 'Live Logs', icon: Zap },
    { id: 'settings', name: 'Settings', icon: Settings },
  ];

  return (
    <aside className="w-64 bg-dark-card/50 backdrop-blur-md border-r border-dark-border flex flex-col h-screen sticky top-0">
      <div className="p-6 border-b border-dark-border">
        <h2 className="text-sm font-semibold text-gray-400 uppercase tracking-wider">Navigation</h2>
      </div>

      <nav className="flex-1 p-4 space-y-2">
        {tabs.map((tab, index) => {
          const Icon = tab.icon;
          const isActive = activeTab === tab.id;

          return (
            <motion.button
              type="button"
              key={tab.id}
              onClick={() => onTabChange(tab.id)}
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: index * 0.05 }}
              className={`w-full flex items-center gap-3 px-4 py-3 rounded-lg transition-all ${
                isActive
                  ? 'bg-accent-blue/20 border border-accent-blue/50 text-accent-blue'
                  : 'text-gray-400 hover:bg-dark-border'
              }`}
            >
              <Icon size={18} />
              <span className="text-sm font-medium">{tab.name}</span>
              {isActive && (
                <motion.div
                  className="ml-auto w-2 h-2 bg-accent-blue rounded-full"
                  layoutId="activeIndicator"
                />
              )}
            </motion.button>
          );
        })}
      </nav>

      <div className="p-4 border-t border-dark-border space-y-3">
        <div className="bg-accent-purple/10 border border-accent-purple/30 rounded-lg p-4">
          <p className="text-xs font-semibold text-accent-purple mb-2">⚡ Quick Stats</p>
          <div className="space-y-2 text-xs text-gray-400">
            <div className="flex justify-between">
              <span>Active Incidents:</span>
              <span className="text-accent-red font-semibold">{activeIncidents}</span>
            </div>
            <div className="flex justify-between">
              <span>Critical Alerts:</span>
              <span className="text-orange-400 font-semibold">{criticalAlerts}</span>
            </div>
            <div className="flex justify-between">
              <span>System Health:</span>
              <span className="text-green-400 font-semibold">{systemHealth}%</span>
            </div>
          </div>
        </div>

      </div>
    </aside>
  );
}

export default Sidebar;
