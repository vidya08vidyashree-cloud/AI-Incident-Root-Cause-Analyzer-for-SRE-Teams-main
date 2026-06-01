import React, { useEffect, useMemo, useState } from 'react';
import { motion } from 'framer-motion';
import { Search, Activity, CircleDot, Zap, ShieldCheck, AlertTriangle } from 'lucide-react';
import { logsAPI } from '../services/api';

const SEVERITIES = ['ALL', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'];
const SERVICES = ['ALL', 'payment-api', 'auth-service', 'checkout-service', 'inventory-service', 'analytics-service'];
const TIME_RANGES = [
  { id: '5m', label: 'Last 5m', minutes: 5 },
  { id: '15m', label: 'Last 15m', minutes: 15 },
  { id: '30m', label: 'Last 30m', minutes: 30 }
];

function formatTime(timestamp) {
  const date = new Date(timestamp);
  return date.toLocaleTimeString('en-US', { hour12: false });
}

function LiveLogs() {
  const [logs, setLogs] = useState([]);
  const [summary, setSummary] = useState({});
  const [trends, setTrends] = useState({});
  const [severity, setSeverity] = useState('ALL');
  const [service, setService] = useState('ALL');
  const [search, setSearch] = useState('');
  const [timeRange, setTimeRange] = useState('5m');
  const [loading, setLoading] = useState(false);

  const fetchLiveData = async () => {
    setLoading(true);
    try {
      const [liveResponse, summaryResponse, trendsResponse] = await Promise.all([
        logsAPI.getLive(60),
        logsAPI.getSummary(),
        logsAPI.getTrends()
      ]);
      setLogs(liveResponse.data.data || []);
      setSummary(summaryResponse.data.data || {});
      setTrends(trendsResponse.data.data || {});
    } catch (error) {
      console.error('Failed to load live logs:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLiveData();
    const interval = setInterval(fetchLiveData, 3000);
    return () => clearInterval(interval);
  }, []);

  const filteredLogs = useMemo(() => {
    const minutes = TIME_RANGES.find((item) => item.id === timeRange)?.minutes || 5;
    const cutoff = Date.now() - minutes * 60 * 1000;

    return logs.filter((log) => {
      if (severity !== 'ALL' && log.level !== severity) {
        return false;
      }
      if (service !== 'ALL' && log.service !== service) {
        return false;
      }
      if (search && !log.message.toLowerCase().includes(search.toLowerCase()) && !log.service.toLowerCase().includes(search.toLowerCase())) {
        return false;
      }
      return new Date(log.timestamp).getTime() >= cutoff;
    });
  }, [logs, severity, service, search, timeRange]);

  const severityStyles = {
    INFO: 'bg-blue-500/15 text-blue-300',
    WARNING: 'bg-yellow-500/15 text-yellow-300',
    ERROR: 'bg-orange-500/15 text-orange-300',
    CRITICAL: 'bg-red-500/15 text-red-300',
    ALL: 'bg-gray-700/20 text-gray-300'
  };

  return (
    <div className="space-y-6">
      <div className="rounded-3xl border border-dark-border bg-dark-card/70 p-8 shadow-xl shadow-black/20 backdrop-blur-xl">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.3em] text-accent-purple">Live Infrastructure Logs</p>
            <h1 className="mt-3 text-4xl font-semibold text-white">Monitor real-time logs, incidents, and AI-powered diagnostics from connected backend services.</h1>
          </div>
          <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
            {[
              { label: 'Logs / Min', value: summary.logs_per_min || 0, icon: Activity },
              { label: 'Active Services', value: summary.active_services || 0, icon: CircleDot },
              { label: 'Critical Errors', value: summary.critical_errors || 0, icon: AlertTriangle },
              { label: 'AI Correlated Incidents', value: summary.ai_correlated_incidents || 0, icon: ShieldCheck }
            ].map((card) => (
              <div key={card.label} className="rounded-3xl border border-dark-border bg-dark-bg/80 p-5 shadow-inner shadow-black/10">
                <div className="flex items-center gap-3 text-accent-purple">
                  <card.icon size={20} />
                  <p className="text-xs uppercase tracking-[0.3em] text-gray-400">{card.label}</p>
                </div>
                <p className="mt-4 text-4xl font-semibold text-white">{card.value}</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="rounded-3xl border border-dark-border bg-dark-card/70 p-6 backdrop-blur-xl">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
          <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
            <div className="rounded-2xl border border-dark-border bg-dark-bg/80 p-4">
              <label className="block text-xs font-semibold uppercase text-gray-400">Severity</label>
              <select value={severity} onChange={(e) => setSeverity(e.target.value)} className="mt-3 w-full rounded-2xl border border-dark-border bg-dark-bg/80 px-4 py-3 text-sm text-white outline-none focus:border-accent-blue/50">
                {SEVERITIES.map((item) => (
                  <option key={item} value={item}>{item}</option>
                ))}
              </select>
            </div>
            <div className="rounded-2xl border border-dark-border bg-dark-bg/80 p-4">
              <label className="block text-xs font-semibold uppercase text-gray-400">Service</label>
              <select value={service} onChange={(e) => setService(e.target.value)} className="mt-3 w-full rounded-2xl border border-dark-border bg-dark-bg/80 px-4 py-3 text-sm text-white outline-none focus:border-accent-blue/50">
                {SERVICES.map((item) => (
                  <option key={item} value={item}>{item}</option>
                ))}
              </select>
            </div>
            <div className="rounded-2xl border border-dark-border bg-dark-bg/80 p-4">
              <label className="block text-xs font-semibold uppercase text-gray-400">Search logs</label>
              <div className="relative mt-3">
                <Search className="pointer-events-none absolute left-4 top-4 text-gray-500" size={16} />
                <input
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  placeholder="Search messages or services"
                  className="w-full rounded-2xl border border-dark-border bg-dark-bg/80 px-10 py-3 text-sm text-white outline-none focus:border-accent-blue/50"
                />
              </div>
            </div>
            <div className="rounded-2xl border border-dark-border bg-dark-bg/80 p-4">
              <label className="block text-xs font-semibold uppercase text-gray-400">Time range</label>
              <select value={timeRange} onChange={(e) => setTimeRange(e.target.value)} className="mt-3 w-full rounded-2xl border border-dark-border bg-dark-bg/80 px-4 py-3 text-sm text-white outline-none focus:border-accent-blue/50">
                {TIME_RANGES.map((item) => (
                  <option key={item.id} value={item.id}>{item.label}</option>
                ))}
              </select>
            </div>
          </div>
        </div>
      </div>

      <div className="grid gap-6 xl:grid-cols-[1.8fr_1fr]">
        <div className="rounded-3xl border border-dark-border bg-dark-card/70 p-6 shadow-xl shadow-black/10 overflow-hidden">
          <div className="flex items-center justify-between gap-3 mb-6">
            <div>
              <h2 className="text-2xl font-semibold text-white">Live log stream</h2>
              <p className="text-sm text-gray-400 mt-1">Auto-refreshing every few seconds with production-grade service events.</p>
            </div>
            <span className="rounded-full bg-accent-blue/10 px-4 py-2 text-xs uppercase tracking-[0.3em] text-accent-blue">{loading ? 'Streaming…' : 'Live'}</span>
          </div>

          <div className="h-[650px] overflow-y-auto rounded-3xl border border-dark-border bg-black/20 p-4 text-sm text-gray-200 shadow-inner shadow-black/20">
            {filteredLogs.length === 0 ? (
              <div className="flex min-h-[320px] items-center justify-center text-gray-500">No logs match the current filters.</div>
            ) : (
              <div className="space-y-4">
                {filteredLogs.map((log, idx) => (
                  <motion.div
                    key={`${log.trace_id}-${idx}`}
                    initial={{ opacity: 0, y: 8 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.2, delay: idx * 0.01 }}
                    className="rounded-3xl border border-dark-border bg-[#071011]/90 p-5 shadow-[inset_0_0_20px_rgba(255,255,255,0.02)]"
                  >
                    <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                      <div className="flex items-center gap-3">
                        <span className="text-xs text-gray-500">[{formatTime(log.timestamp)}]</span>
                        <span className="text-xs text-gray-500">{log.service}</span>
                        <span className={`rounded-full px-3 py-1 text-[11px] font-semibold uppercase ${severityStyles[log.level]}`}>
                          {log.level}
                        </span>
                      </div>
                      <div className="text-xs text-gray-500">{log.trace_id}</div>
                    </div>
                    <p className={`mt-4 text-sm leading-7 ${log.level === 'CRITICAL' ? 'text-white' : 'text-gray-300'}`}>{log.message}</p>
                    {log.level === 'CRITICAL' && (
                      <div className="mt-4 inline-flex animate-pulse rounded-full bg-red-500/10 px-3 py-1 text-xs text-red-300">
                        Critical event requires immediate attention
                      </div>
                    )}
                  </motion.div>
                ))}
              </div>
            )}
          </div>
        </div>

        <div className="space-y-6">
          <div className="rounded-3xl border border-dark-border bg-dark-card/70 p-6">
            <div className="flex items-center justify-between gap-4 mb-6">
              <div>
                <h3 className="text-xl font-semibold text-white">AI Log Analysis</h3>
                <p className="text-sm text-gray-400 mt-1">Modeled diagnostics and recommended remediation from the live stream.</p>
              </div>
              <Zap className="text-accent-purple" size={20} />
            </div>
            <div className="space-y-4">
              <div className="rounded-3xl border border-dark-border bg-dark-bg/80 p-5">
                <p className="text-xs uppercase tracking-[0.3em] text-gray-400">Most common error</p>
                <p className="mt-3 text-lg font-semibold text-white">{trends.most_common_error || 'No dominant error detected'}</p>
              </div>
              <div className="rounded-3xl border border-dark-border bg-dark-bg/80 p-5">
                <p className="text-xs uppercase tracking-[0.3em] text-gray-400">Error trend</p>
                <p className="mt-3 text-lg font-semibold text-white">{trends.error_trend ? trends.error_trend.charAt(0).toUpperCase() + trends.error_trend.slice(1) : 'Stable'}</p>
              </div>
              <div className="rounded-3xl border border-dark-border bg-dark-bg/80 p-5">
                <p className="text-xs uppercase tracking-[0.3em] text-gray-400">Likely root cause</p>
                <p className="mt-3 text-sm leading-7 text-gray-300">{trends.likely_root_cause || 'No root cause available at this time.'}</p>
              </div>
              <div className="rounded-3xl border border-dark-border bg-dark-bg/80 p-5">
                <div className="flex items-center justify-between">
                  <p className="text-xs uppercase tracking-[0.3em] text-gray-400">AI confidence</p>
                  <span className="rounded-full bg-accent-blue/10 px-3 py-1 text-xs text-accent-blue">{trends.confidence || '—'}</span>
                </div>
                <p className="mt-3 text-sm leading-7 text-gray-300">{trends.recommended_fix || 'No recommendation available.'}</p>
              </div>
            </div>
          </div>

          <div className="rounded-3xl border border-dark-border bg-dark-card/70 p-6">
            <h3 className="text-xl font-semibold text-white mb-4">Incident correlation</h3>
            <div className="grid gap-4">
              <div className="rounded-3xl border border-dark-border bg-dark-bg/80 p-4">
                <p className="text-xs uppercase tracking-[0.3em] text-gray-400">Correlated Incidents</p>
                <p className="mt-3 text-3xl font-semibold text-white">{summary.ai_correlated_incidents || 0}</p>
              </div>
              <div className="rounded-3xl border border-dark-border bg-dark-bg/80 p-4">
                <p className="text-xs uppercase tracking-[0.3em] text-gray-400">Last updated</p>
                <p className="mt-3 text-sm text-gray-300">{new Date(summary.timestamp || Date.now()).toLocaleTimeString('en-US', { hour12: false })}</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default LiveLogs;
