import React from 'react';
import { motion } from 'framer-motion';
import { LineChart, Line, AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

function ChartsSection({ metrics }) {
  // Generate mock chart data
  const generateChartData = () => {
    const data = [];
    for (let i = 0; i < 20; i++) {
      data.push({
        time: `${10 + Math.floor(i / 4)}:${(i % 4) * 15}`,
        cpu: Math.max(20, Math.min(95, 40 + Math.random() * 50 - 10)),
        memory: Math.max(30, Math.min(95, 50 + Math.random() * 40 - 10)),
        latency: Math.max(50, Math.min(3000, 200 + Math.random() * 800 - 200)),
        errors: Math.max(0, Math.random() * 5),
      });
    }
    return data;
  };

  const chartData = generateChartData();

  const charts = [
    {
      title: 'CPU & Memory Usage',
      data: chartData,
      lines: [
        { dataKey: 'cpu', stroke: '#f97316', name: 'CPU' },
        { dataKey: 'memory', stroke: '#3b82f6', name: 'Memory' },
      ],
      yAxisDomain: [0, 100],
      unit: '%',
    },
    {
      title: 'API Latency Trend',
      data: chartData,
      lines: [
        { dataKey: 'latency', stroke: '#8b5cf6', name: 'Latency' },
      ],
      yAxisDomain: [0, 3000],
      unit: 'ms',
    },
  ];

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 gap-6">
        {charts.map((chart, index) => (
          <motion.div
            key={chart.title}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.1 }}
            className="bg-dark-card/50 backdrop-blur-md border border-dark-border rounded-xl p-6"
          >
            <h3 className="text-lg font-semibold mb-4">{chart.title}</h3>
            
            <ResponsiveContainer width="100%" height={250}>
              <AreaChart data={chart.data}>
                <defs>
                  <linearGradient id="colorGradient" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3} />
                    <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#2d3748" />
                <XAxis dataKey="time" stroke="#6b7280" />
                <YAxis stroke="#6b7280" domain={chart.yAxisDomain} />
                <Tooltip 
                  contentStyle={{
                    backgroundColor: '#1a1f2e',
                    border: '1px solid #2d3748',
                    borderRadius: '8px',
                  }}
                  labelStyle={{ color: '#fff' }}
                />
                {chart.lines.map((line, idx) => (
                  <Area
                    key={idx}
                    type="monotone"
                    dataKey={line.dataKey}
                    stroke={line.stroke}
                    fill={idx === 0 ? 'url(#colorGradient)' : 'none'}
                    fillOpacity={1}
                    strokeWidth={2}
                  />
                ))}
              </AreaChart>
            </ResponsiveContainer>
          </motion.div>
        ))}
      </div>

      {/* Error Rate Card */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.2 }}
        className="bg-dark-card/50 backdrop-blur-md border border-dark-border rounded-xl p-6"
      >
        <h3 className="text-lg font-semibold mb-4">Error Rate & Requests/Min</h3>
        
        <ResponsiveContainer width="100%" height={250}>
          <LineChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#2d3748" />
            <XAxis dataKey="time" stroke="#6b7280" />
            <YAxis stroke="#6b7280" />
            <Tooltip
              contentStyle={{
                backgroundColor: '#1a1f2e',
                border: '1px solid #2d3748',
                borderRadius: '8px',
              }}
              labelStyle={{ color: '#fff' }}
            />
            <Line
              type="monotone"
              dataKey="errors"
              stroke="#ef4444"
              strokeWidth={2}
              dot={false}
              name="Error Rate %"
            />
          </LineChart>
        </ResponsiveContainer>
      </motion.div>
    </div>
  );
}

export default ChartsSection;
