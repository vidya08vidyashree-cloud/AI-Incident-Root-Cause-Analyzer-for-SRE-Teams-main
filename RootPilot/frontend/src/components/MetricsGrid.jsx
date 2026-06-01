import React from 'react';
import { motion } from 'framer-motion';
import StatCard from './StatCard';
import { AlertCircle, Zap, Activity, TrendingUp, Wind, Server } from 'lucide-react';

function MetricsGrid({ metrics, activeIncidents = 0, criticalAlerts = 0, healthyServices = 6 }) {
  const stats = [
    {
      title: 'Active Incidents',
      value: activeIncidents,
      unit: 'incidents',
      icon: AlertCircle,
      color: 'red',
      trend: activeIncidents > 3 ? 'up' : 'down',
      trendValue: activeIncidents > 3 ? '+10%' : '-15%',
    },
    {
      title: 'CPU Usage',
      value: Math.round(metrics.cpu || 0),
      unit: '%',
      icon: Zap,
      color: 'orange',
      trend: 'up',
      trendValue: '+12%',
    },
    {
      title: 'Memory Usage',
      value: Math.round(metrics.memory || 0),
      unit: '%',
      icon: Activity,
      color: 'blue',
      trend: 'stable',
      trendValue: '→',
    },
    {
      title: 'API Latency',
      value: Math.round(metrics.latency || 0),
      unit: 'ms',
      icon: TrendingUp,
      color: 'purple',
      trend: 'down',
      trendValue: '-8%',
    },
    {
      title: 'Critical Alerts',
      value: criticalAlerts,
      unit: 'alerts',
      icon: Wind,
      color: 'yellow',
      trend: criticalAlerts > 1 ? 'up' : 'down',
      trendValue: criticalAlerts > 1 ? '+20%' : '-25%',
    },
    {
      title: 'Healthy Services',
      value: healthyServices,
      unit: 'services',
      icon: Server,
      color: 'green',
      trend: 'stable',
      trendValue: '→',
    },
  ];

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      {stats.map((stat, index) => (
        <motion.div
          key={stat.title}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: index * 0.1 }}
        >
          <StatCard {...stat} />
        </motion.div>
      ))}
    </div>
  );
}

export default MetricsGrid;
