import React, { useState, useEffect, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useNavigate } from 'react-router-dom';
import Navbar from '../components/Navbar';
import Sidebar from '../components/Sidebar';
import MetricsGrid from '../components/MetricsGrid';
import ChartsSection from '../components/ChartsSection';
import IncidentsFeed from '../components/IncidentsFeed';
import IncidentModal from '../components/IncidentModal';
import AlertNotification from '../components/AlertNotification';
import SimulationPanel from '../components/SimulationPanel';
import LiveLogs from './LiveLogs';
import { incidentsAPI, metricsAPI, externalAPI, projectAPI } from '../services/api';

function Dashboard() {
  const navigate = useNavigate();
  const [metrics, setMetrics] = useState({
    cpu: 0,
    memory: 0,
    latency: 0,
    error_rate: 0,
    requests_per_minute: 0,
  });

  const [incidents, setIncidents] = useState([]);
  const [selectedIncident, setSelectedIncident] = useState(null);
  const [showIncidentModal, setShowIncidentModal] = useState(false);
  const [showNotifications, setShowNotifications] = useState(false);
  const [showSettingsPanel, setShowSettingsPanel] = useState(false);
  const [alerts, setAlerts] = useState([]);
  const [activeTab, setActiveTab] = useState('overview');
  const [projectUploadFiles, setProjectUploadFiles] = useState([]);
  const [projectUploadResult, setProjectUploadResult] = useState(null);
  const [projectUploadLoading, setProjectUploadLoading] = useState(false);
  const [liveFeed, setLiveFeed] = useState([]);
  const [selectedEvent, setSelectedEvent] = useState(null);
  const [showSimulation, setShowSimulation] = useState(false);
  const [externalSummary, setExternalSummary] = useState({
    event_count: 0,
    active_incidents: 0,
    active_alerts: 0,
    unread_alerts: 0,
    critical_alerts: 0,
    correlated_alerts: 0,
  });
  const [externalAlerts, setExternalAlerts] = useState([]);
  const [loading, setLoading] = useState(true);

  const fetchMetrics = useCallback(async (isIncident = false) => {
    try {
      const response = await metricsAPI.getCurrent({ incident: isIncident });
      setMetrics(response.data.data);
    } catch (error) {
      console.error('Failed to fetch metrics:', error);
    }
  }, []);

  const fetchIncidents = useCallback(async () => {
    try {
      const response = await incidentsAPI.getActiveGrouped();
      setIncidents(response.data.data);
    } catch (error) {
      console.error('Failed to fetch incidents:', error);
    }
  }, []);

  const activeIncidentCount = externalSummary.active_incidents || incidents.length;
  const criticalFailureCount = externalSummary.critical_alerts || incidents.filter(incident => incident.severity === 'CRITICAL').length;
  const healthPenalty = Math.max(0, activeIncidentCount * 4 + criticalFailureCount * 8 + Math.max(0, Math.floor((externalSummary.event_count || 0) / 15) - 1));
  const systemHealth = Math.max(70, Math.min(99, 100 - healthPenalty));

  useEffect(() => {
    // Initial load
    const initializeData = async () => {
      setLoading(true);
      await Promise.all([fetchMetrics(), fetchIncidents()]);
      setLoading(false);
    };

    initializeData();

    // Set up polling
    const metricsInterval = setInterval(() => fetchMetrics(incidents.length > 0), 3000);
    const incidentsInterval = setInterval(() => fetchIncidents(), 2000);

    return () => {
      clearInterval(metricsInterval);
      clearInterval(incidentsInterval);
    };
  }, [fetchMetrics, fetchIncidents, incidents.length]);

  const fetchLiveFeed = useCallback(async () => {
    try {
      const response = await externalAPI.getLiveFeed(20);
      const feed = response.data.data || [];
      setLiveFeed(feed);

      if (feed.length) {
        const newest = feed[0];
        setSelectedEvent(prev => (prev && prev.id === newest.id ? prev : newest));
      }
    } catch (error) {
      console.error('Failed to fetch external feed:', error);
    }
  }, []);

  const fetchExternalSummary = useCallback(async () => {
    try {
      const response = await externalAPI.getSummary();
      setExternalSummary(response.data.summary || response.data || {});
    } catch (error) {
      console.error('Failed to fetch external summary:', error);
    }
  }, []);

  const fetchExternalAlerts = useCallback(async (limit = 8) => {
    try {
      const response = await externalAPI.getAlerts(limit);
      setExternalAlerts(response.data.data || []);
    } catch (error) {
      console.error('Failed to fetch external alerts:', error);
    }
  }, []);

  useEffect(() => {
    fetchLiveFeed();
    fetchExternalSummary();
    fetchExternalAlerts();

    const interval = setInterval(() => {
      fetchLiveFeed();
      fetchExternalSummary();
      fetchExternalAlerts();
    }, 3000);

    return () => clearInterval(interval);
  }, [fetchLiveFeed, fetchExternalSummary, fetchExternalAlerts]);

  const handleSelectIncident = (incident) => {
    setSelectedIncident(incident);
    setShowIncidentModal(true);
  };

  const handleSelectEvent = (event) => {
    setSelectedEvent(event);
  };

  const handleSimulate = async (scenario) => {
    try {
      await incidentsAPI.simulate(scenario);
      await fetchIncidents();
    } catch (error) {
      console.error('Failed to simulate incident:', error);
    }
  };

  const handleResolveIncident = async (incident) => {
    const incidentIds = incident.incident_ids || incident.grouped_ids || [incident.id];

    try {
      await Promise.all(incidentIds.map(id => incidentsAPI.resolve(id)));
      await fetchIncidents();
      setShowIncidentModal(false);
      setSelectedIncident(null);
    } catch (error) {
      console.error('Failed to resolve incident:', error);
    }
  };


  const handleProjectFileChange = (event) => {
    const files = event.target.files ? Array.from(event.target.files) : [];
    setProjectUploadFiles(files);
    setProjectUploadResult(null);
  };

  const uploadProjectFile = async () => {
    if (!projectUploadFiles.length) {
      return;
    }

    try {
      setProjectUploadLoading(true);
      const formData = new FormData();
      projectUploadFiles.forEach((file) => {
        formData.append('files', file, file.webkitRelativePath || file.name);
      });

      const response = await projectAPI.upload(formData);
      setProjectUploadResult(response.data.data || response.data);
    } catch (error) {
      console.error('Failed to upload project file:', error);
      setProjectUploadResult({
        error: true,
        message: 'Upload failed. Please try again with a supported project folder or archive.'
      });
    } finally {
      setProjectUploadLoading(false);
    }
  };

  useEffect(() => {
    if (activeTab === 'upload-project') {
      navigate('/upload-project');
    }
  }, [activeTab, navigate]);

  const notificationItems = [
    { id: 1, title: 'New critical incident', message: 'Database connection pool exhaustion detected.', time: '2m ago' },
    { id: 2, title: 'Incident workflow updated', message: 'New incident actions are ready for review.', time: '10m ago' },
    { id: 3, title: 'Metrics spike detected', message: 'CPU usage exceeded 90% on service api-gateway.', time: '15m ago' },
  ];

  const renderSection = () => {
    switch (activeTab) {
      case 'incidents':
        return (
          <div className="space-y-6">
            <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between mb-4">
              <div>
                <h2 className="text-3xl font-bold">Incident Management</h2>
                <p className="text-gray-400 mt-1">Review active incidents and take action.</p>
              </div>
              <button
                type="button"
                onClick={() => setShowSimulation(true)}
                className="px-4 py-2 bg-accent-purple/20 border border-accent-purple/50 rounded-lg text-sm font-medium hover:bg-accent-purple/30 transition-colors"
              >
                Create New Incident
              </button>
            </div>
            <IncidentsFeed incidents={incidents} onSelectIncident={handleSelectIncident} />
            {showSimulation && (
              <SimulationPanel onSimulate={handleSimulate} onClose={() => setShowSimulation(false)} />
            )}
          </div>
        );
      case 'metrics':
        return (
          <div className="space-y-6">
            <div>
              <h2 className="text-3xl font-bold">Metrics Overview</h2>
              <p className="text-gray-400 mt-1">Deep-dive into system metrics and trends.</p>
            </div>
            <MetricsGrid metrics={metrics} />
            <ChartsSection metrics={metrics} />
          </div>
        );
      case 'live-logs':
        return <LiveLogs />;
      case 'monitoring':
        return (
          <div className="space-y-6">
            <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
              <div>
                <h2 className="text-3xl font-bold">External Monitoring</h2>
                <p className="text-gray-400 mt-1">Track external telemetry, alerts, and live event traffic.</p>
              </div>
              <button
                type="button"
                onClick={() => {
                  fetchLiveFeed();
                  fetchExternalSummary();
                  fetchExternalAlerts();
                }}
                className="w-full sm:w-auto px-4 py-2 bg-accent-purple/20 border border-accent-purple/50 rounded-lg text-sm font-medium hover:bg-accent-purple/30 transition-colors"
              >
                Refresh Feed
              </button>
            </div>

            <div className="grid grid-cols-1 xl:grid-cols-[1.7fr_0.95fr] gap-6">
              <div className="space-y-6">
                <div className="grid grid-cols-1 sm:grid-cols-4 gap-4">
                  <div className="rounded-2xl border border-dark-border bg-dark-card/60 p-5">
                    <p className="text-sm uppercase tracking-wider text-gray-400">Event Stream</p>
                    <p className="mt-3 text-4xl font-semibold text-white">{externalSummary.event_count}</p>
                    <p className="text-sm text-gray-500 mt-2">Recent logs, metrics and error traffic.</p>
                  </div>
                  <div className="rounded-2xl border border-dark-border bg-dark-card/60 p-5">
                    <p className="text-sm uppercase tracking-wider text-gray-400">Active Incidents</p>
                    <p className="mt-3 text-4xl font-semibold text-white">{externalSummary.active_incidents}</p>
                    <p className="text-sm text-gray-500 mt-2">Automatically detected by telemetry analysis.</p>
                  </div>
                  <div className="rounded-2xl border border-dark-border bg-dark-card/60 p-5">
                    <p className="text-sm uppercase tracking-wider text-gray-400">Realtime Alerts</p>
                    <p className="mt-3 text-4xl font-semibold text-white">{externalSummary.active_alerts}</p>
                    <p className="text-sm text-gray-500 mt-2">Critical and high-priority alerts flying in now.</p>
                  </div>
                  <div className="rounded-2xl border border-dark-border bg-dark-card/60 p-5">
                    <p className="text-sm uppercase tracking-wider text-gray-400">Correlated Alerts</p>
                    <p className="mt-3 text-4xl font-semibold text-white">{externalSummary.correlated_alerts}</p>
                    <p className="text-sm text-gray-500 mt-2">Alerts grouped by incident lineage.</p>
                  </div>
                </div>

                <div className="grid gap-6 lg:grid-cols-[1.45fr_0.95fr]">
                  <div className="rounded-2xl border border-dark-border bg-dark-card/60 p-6">
                    <div className="flex items-center justify-between mb-4">
                      <div>
                        <h3 className="text-xl font-semibold">Live Logs Feed</h3>
                        <p className="text-sm text-gray-400 mt-1">Auto-streamed from external services every few seconds.</p>
                      </div>
                      <span className="text-sm text-gray-400">{liveFeed.length} events</span>
                    </div>
                    <div className="space-y-3">
                      {liveFeed.length > 0 ? (
                        liveFeed.map(event => (
                          <button
                            key={event.id}
                            type="button"
                            onClick={() => handleSelectEvent(event)}
                            className={`w-full text-left rounded-2xl border p-4 transition-colors ${selectedEvent?.id === event.id ? 'border-accent-blue/60 bg-accent-blue/10' : 'border-dark-border bg-dark-bg/80 hover:border-accent-purple/50 hover:bg-dark-card/80'}`}
                          >
                            <div className="flex items-center justify-between gap-4">
                              <div>
                                <p className="font-semibold text-white">{event.service}</p>
                                <p className="text-sm text-gray-400">{event.issue_type.replace('_', ' ')}</p>
                              </div>
                              <span className={`rounded-full px-3 py-1 text-xs font-semibold uppercase ${event.severity === 'CRITICAL' ? 'bg-red-500/20 text-red-300' : event.severity === 'HIGH' ? 'bg-orange-500/20 text-orange-300' : 'bg-green-500/20 text-green-300'}`}>
                                {event.severity}
                              </span>
                            </div>
                            <p className="mt-3 text-sm text-gray-300 truncate">{event.message}</p>
                          </button>
                        ))
                      ) : (
                        <p className="text-gray-400">Real-time log traffic will appear here once services begin streaming.</p>
                      )}
                    </div>
                  </div>

                  <div className="space-y-6">
                    <div className="rounded-2xl border border-dark-border bg-dark-card/60 p-6">
                      <div className="flex items-center justify-between mb-4">
                        <h3 className="text-xl font-semibold">Real-time Alerts</h3>
                        <span className="text-sm text-gray-400">Live incident signals</span>
                      </div>
                      <div className="space-y-3">
                        {externalAlerts.length > 0 ? (
                          externalAlerts.map(alert => (
                            <div key={alert.id} className="rounded-2xl border border-dark-border bg-dark-bg/80 p-4">
                              <div className="flex items-center justify-between gap-4">
                                <div>
                                  <p className="font-semibold text-white">{alert.title}</p>
                                  <p className="text-sm text-gray-400">{alert.service}</p>
                                </div>
                                <span className={`whitespace-nowrap rounded-full px-3 py-1 text-xs font-semibold uppercase ${alert.severity === 'CRITICAL' ? 'bg-red-500/20 text-red-300' : alert.severity === 'HIGH' ? 'bg-orange-500/20 text-orange-300' : 'bg-green-500/20 text-green-300'}`}>
                                  {alert.severity}
                                </span>
                              </div>
                              <p className="mt-3 text-sm text-gray-400">{alert.description}</p>
                            </div>
                          ))
                        ) : (
                          <p className="text-gray-400">No active alerts currently. Monitoring remains active.</p>
                        )}
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              <div className="space-y-6">
                <div className="rounded-2xl border border-dark-border bg-dark-card/60 p-6">
                  <div className="flex items-center justify-between mb-4">
                    <h3 className="text-xl font-semibold">Event Details</h3>
                    {selectedEvent && <span className="text-sm text-gray-400">{selectedEvent.service}</span>}
                  </div>
                  {selectedEvent ? (
                    <div className="space-y-4 text-sm text-gray-300">
                      <div>
                        <p className="text-sm uppercase tracking-wide text-gray-500">Issue Type</p>
                        <p className="mt-2 text-white">{selectedEvent.issue_type?.replace('_', ' ') || 'Unknown'}</p>
                      </div>
                      <div>
                        <p className="text-sm uppercase tracking-wide text-gray-500">Severity</p>
                        <p className="mt-2 text-white">{selectedEvent.severity || 'N/A'}</p>
                      </div>
                      <div>
                        <p className="text-sm uppercase tracking-wide text-gray-500">Message</p>
                        <p className="mt-2 text-gray-300">{selectedEvent.message || 'No message available.'}</p>
                      </div>
                      {selectedEvent.stack_trace && (
                        <div className="rounded-2xl bg-dark-bg/80 p-3 border border-dark-border">
                          <p className="text-sm uppercase tracking-wide text-gray-500">Stack Trace</p>
                          <pre className="mt-3 max-h-40 overflow-auto text-xs text-gray-300 whitespace-pre-wrap">{selectedEvent.stack_trace}</pre>
                        </div>
                      )}
                    </div>
                  ) : (
                    <p className="text-gray-400">Select an event to view details.</p>
                  )}
                </div>

                <div className="rounded-2xl border border-dark-border bg-dark-card/60 p-6">
                  <h3 className="text-xl font-semibold mb-4">Infrastructure Overview</h3>
                  <div className="grid gap-4">
                    <div className="rounded-2xl border border-dark-border bg-dark-bg/80 p-4">
                      <p className="text-sm text-gray-400">CPU Utilization</p>
                      <p className="mt-2 text-3xl font-semibold text-white">{metrics.cpu}%</p>
                    </div>
                    <div className="rounded-2xl border border-dark-border bg-dark-bg/80 p-4">
                      <p className="text-sm text-gray-400">Memory Utilization</p>
                      <p className="mt-2 text-3xl font-semibold text-white">{metrics.memory}%</p>
                    </div>
                    <div className="rounded-2xl border border-dark-border bg-dark-bg/80 p-4">
                      <p className="text-sm text-gray-400">Latency</p>
                      <p className="mt-2 text-3xl font-semibold text-white">{metrics.latency} ms</p>
                    </div>
                    <div className="rounded-2xl border border-dark-border bg-dark-bg/80 p-4">
                      <p className="text-sm text-gray-400">External Event Load</p>
                      <p className="mt-2 text-3xl font-semibold text-white">{externalSummary.event_count}</p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        );
      case 'settings':
        return (
          <div className="space-y-6">
            <div>
              <h2 className="text-3xl font-bold">Settings</h2>
              <p className="text-gray-400 mt-1">Adjust dashboard preferences and integrations.</p>
            </div>
            <div className="grid gap-4 lg:grid-cols-2">
              <div className="bg-dark-card/50 border border-dark-border rounded-xl p-6 space-y-4">
                <h3 className="text-lg font-semibold">General</h3>
                <div className="space-y-3">
                  <div className="flex items-center justify-between rounded-lg border border-dark-border bg-dark-bg/80 p-4">
                    <span>Auto refresh metrics</span>
                    <span className="text-sm text-gray-400">Enabled</span>
                  </div>
                  <div className="flex items-center justify-between rounded-lg border border-dark-border bg-dark-bg/80 p-4">
                    <span>Notification sound</span>
                    <span className="text-sm text-gray-400">Enabled</span>
                  </div>
                </div>
              </div>
              <div className="bg-dark-card/50 border border-dark-border rounded-xl p-6 space-y-4">
                <h3 className="text-lg font-semibold">Integrations</h3>
                <div className="space-y-3">
                  <div className="flex items-center justify-between rounded-lg border border-dark-border bg-dark-bg/80 p-4">
                    <span>AI Assistant</span>
                    <span className="text-sm text-gray-400">Active</span>
                  </div>
                  <div className="flex items-center justify-between rounded-lg border border-dark-border bg-dark-bg/80 p-4">
                    <span>Log Streaming</span>
                    <span className="text-sm text-gray-400">Enabled</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        );
      default:
        return (
          <>
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5 }}
            >
              <div className="flex justify-between items-center mb-6">
                <div>
                  <h1 className="text-3xl font-bold">Dashboard</h1>
                  <p className="text-gray-400 mt-1">Real-time infrastructure monitoring & incident management</p>
                </div>
              </div>
            </motion.div>

            <MetricsGrid metrics={metrics} />

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mt-6">
              <div className="lg:col-span-2">
                <ChartsSection metrics={metrics} />
              </div>
              <div>
                <IncidentsFeed incidents={incidents} onSelectIncident={handleSelectIncident} />
              </div>
            </div>

            {showSimulation && (
              <SimulationPanel onSimulate={handleSimulate} onClose={() => setShowSimulation(false)} />
            )}
          </>
        );
    }
  };

  return (
    <div className="flex min-h-screen bg-gradient-to-br from-dark-bg via-dark-card to-dark-bg">
      {/* Sidebar */}
      <Sidebar
        activeTab={activeTab}
        onTabChange={setActiveTab}
        activeIncidents={externalSummary.active_incidents}
        criticalAlerts={externalSummary.critical_alerts}
        systemHealth={systemHealth}
      />

      {/* Main Content */}
      <main className="flex-1">
        <Navbar
          onBellClick={() => setShowNotifications(true)}
          onSettingsClick={() => setShowSettingsPanel(true)}
        />

        <div className="p-6 max-w-7xl mx-auto">
          {/* Alerts */}
          {alerts.length > 0 && (
            <div className="mb-6 space-y-3">
              {alerts.map(alert => (
                <AlertNotification key={alert.id} alert={alert} />
              ))}
            </div>
          )}

          {renderSection()}

          {/* Simulation Panel */}
        </div>
      </main>

      {/* Right Panels */}
      {showNotifications && (
        <AnimatePresence>
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            className="fixed right-6 top-24 z-50 w-80 rounded-2xl border border-dark-border bg-dark-card/95 p-4 shadow-2xl"
          >
            <div className="flex items-center justify-between mb-4">
              <div>
                <h3 className="text-lg font-semibold">Notifications</h3>
                <p className="text-sm text-gray-400">Latest alerts and system updates</p>
              </div>
              <button
                type="button"
                onClick={() => setShowNotifications(false)}
                className="text-gray-400 hover:text-white"
              >
                Close
              </button>
            </div>
            <div className="space-y-3">
              {notificationItems.map(item => (
                <div key={item.id} className="rounded-xl border border-dark-border bg-dark-bg/80 p-3">
                  <p className="font-semibold">{item.title}</p>
                  <p className="text-sm text-gray-400">{item.message}</p>
                  <p className="text-xs text-gray-500 mt-2">{item.time}</p>
                </div>
              ))}
            </div>
          </motion.div>
        </AnimatePresence>
      )}

      {showSettingsPanel && (
        <AnimatePresence>
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            className="fixed right-6 top-24 z-50 w-96 rounded-2xl border border-dark-border bg-dark-card/95 p-6 shadow-2xl"
          >
            <div className="flex items-center justify-between mb-4">
              <div>
                <h3 className="text-lg font-semibold">Settings</h3>
                <p className="text-sm text-gray-400">Manage dashboard preferences</p>
              </div>
              <button
                type="button"
                onClick={() => setShowSettingsPanel(false)}
                className="text-gray-400 hover:text-white"
              >
                Close
              </button>
            </div>
            <div className="space-y-4">
              <div className="rounded-xl border border-dark-border bg-dark-bg/80 p-4">
                <p className="text-sm font-semibold">Auto-refresh metrics</p>
                <p className="text-xs text-gray-400 mt-1">Poll system metrics every few seconds.</p>
              </div>
              <div className="rounded-xl border border-dark-border bg-dark-bg/80 p-4">
                <p className="text-sm font-semibold">Log Streaming</p>
                <p className="text-xs text-gray-400 mt-1">Receive live event and alert updates.</p>
              </div>
              <div className="rounded-xl border border-dark-border bg-dark-bg/80 p-4">
                <p className="text-sm font-semibold">Notification sound</p>
                <p className="text-xs text-gray-400 mt-1">Receive audio alerts for critical incidents.</p>
              </div>
            </div>
          </motion.div>
        </AnimatePresence>
      )}

      {/* Incident Modal */}
      {showIncidentModal && selectedIncident && (
        <IncidentModal
          incident={selectedIncident}
          onClose={() => setShowIncidentModal(false)}
          onResolve={handleResolveIncident}
        />
      )}
    </div>
  );
}

export default Dashboard;
