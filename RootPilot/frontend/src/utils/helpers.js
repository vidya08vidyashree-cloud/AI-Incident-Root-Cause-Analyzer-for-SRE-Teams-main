// Format utility functions
export const formatNumber = (num) => {
  if (num >= 1000000) {
    return (num / 1000000).toFixed(1) + 'M';
  }
  if (num >= 1000) {
    return (num / 1000).toFixed(1) + 'K';
  }
  return num.toFixed(0);
};

export const formatTime = (timestamp) => {
  const date = new Date(timestamp);
  return date.toLocaleTimeString('en-US', {
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  });
};

export const formatDate = (timestamp) => {
  const date = new Date(timestamp);
  return date.toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric'
  });
};

export const formatRelativeTime = (timestamp) => {
  const date = new Date(timestamp);
  const now = new Date();
  const seconds = Math.floor((now - date) / 1000);

  let interval = seconds / 31536000;
  if (interval > 1) return Math.floor(interval) + ' years ago';

  interval = seconds / 2592000;
  if (interval > 1) return Math.floor(interval) + ' months ago';

  interval = seconds / 86400;
  if (interval > 1) return Math.floor(interval) + ' days ago';

  interval = seconds / 3600;
  if (interval > 1) return Math.floor(interval) + ' hours ago';

  interval = seconds / 60;
  if (interval > 1) return Math.floor(interval) + ' minutes ago';

  return Math.floor(seconds) + ' seconds ago';
};

// Severity mapping
export const getSeverityColor = (severity) => {
  const colors = {
    CRITICAL: '#FF3333',
    HIGH: '#FF9900',
    MEDIUM: '#FFCC00',
    LOW: '#10b981',
    INFO: '#3b82f6',
  };
  return colors[severity?.toUpperCase()] || '#3b82f6';
};

export const getSeverityBgColor = (severity) => {
  const colors = {
    CRITICAL: 'bg-red-900/20 border-red-500/30',
    HIGH: 'bg-orange-900/20 border-orange-500/30',
    MEDIUM: 'bg-yellow-900/20 border-yellow-500/30',
    LOW: 'bg-green-900/20 border-green-500/30',
    INFO: 'bg-blue-900/20 border-blue-500/30',
  };
  return colors[severity?.toUpperCase()] || 'bg-blue-900/20 border-blue-500/30';
};

export const getSeverityIcon = (severity) => {
  const icons = {
    CRITICAL: '🔴',
    HIGH: '🟠',
    MEDIUM: '🟡',
    LOW: '🟢',
    INFO: '🔵',
  };
  return icons[severity?.toUpperCase()] || '🔵';
};

// Data processing utilities
export const groupBy = (array, key) => {
  return array.reduce((result, item) => {
    const group = item[key];
    if (!result[group]) {
      result[group] = [];
    }
    result[group].push(item);
    return result;
  }, {});
};

export const sortByDate = (array, key) => {
  return [...array].sort((a, b) => new Date(b[key]) - new Date(a[key]));
};

// Chart utility
export const generateChartData = (data, timePoints = 20) => {
  if (!Array.isArray(data)) return [];
  
  const result = [];
  const step = Math.ceil(data.length / timePoints);
  
  for (let i = 0; i < data.length; i += step) {
    result.push(data[i]);
  }
  
  return result;
};

// Alert utilities
export const getAlertMessage = (incident) => {
  return `${incident.title} detected on ${incident.affected_services?.join(', ') || 'system'}`;
};

export const classNames = (...classes) => {
  return classes.filter(Boolean).join(' ');
};
