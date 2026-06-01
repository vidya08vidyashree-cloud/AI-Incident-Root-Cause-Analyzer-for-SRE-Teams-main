import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Send, X, Loader } from 'lucide-react';
import { aiAPI } from '../services/api';

function AIPanel({ incident, onClose }) {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content: 'Hi! I\'m RootPilot AI, your SRE expert. I can help you analyze incidents, troubleshoot issues, and recommend fixes. What would you like to know?'
    }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [analysis, setAnalysis] = useState(null);
  const [analysisLoading, setAnalysisLoading] = useState(false);

  const handleSendMessage = async () => {
    if (!input.trim()) return;

    const newMessages = [...messages, { role: 'user', content: input }];
    setMessages(newMessages);
    setInput('');
    setLoading(true);

    try {
      const response = await aiAPI.chat(newMessages);
      setMessages(prev => [
        ...prev,
        { role: 'assistant', content: response.data.response.response }
      ]);
    } catch (error) {
      console.error('Chat error:', error);
      setMessages(prev => [
        ...prev,
        {
          role: 'assistant',
          content: 'I encountered an error processing your request. Please try again.'
        }
      ]);
    } finally {
      setLoading(false);
    }
  };

  const fetchIncidentAnalysis = async (payload) => {
    if (!payload?.id) return;
    try {
      setAnalysisLoading(true);
      const response = await aiAPI.analyze(payload.id);
      setAnalysis(response.data.analysis || response.data.data || response.data);
    } catch (error) {
      console.error('AI analysis error:', error);
    } finally {
      setAnalysisLoading(false);
    }
  };

  useEffect(() => {
    if (incident) {
      fetchIncidentAnalysis(incident);
    }
  }, [incident]);

  return (
    <motion.div
      initial={{ x: 400, opacity: 0 }}
      animate={{ x: 0, opacity: 1 }}
      exit={{ x: 400, opacity: 0 }}
      className="fixed right-0 top-0 h-screen w-96 bg-dark-card border-l border-dark-border flex flex-col shadow-2xl z-40"
    >
      {/* Header */}
      <div className="p-4 border-b border-dark-border flex justify-between items-center bg-dark-card/50 sticky top-0">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 bg-gradient-to-br from-accent-blue to-accent-purple rounded-lg flex items-center justify-center text-sm font-bold">
            🤖
          </div>
          <div>
            <h3 className="font-semibold">RootPilot AI</h3>
            <p className="text-xs text-green-400">Online</p>
          </div>
        </div>
        <button
          type="button"
          onClick={onClose}
          className="p-2 hover:bg-dark-border rounded-lg transition-colors"
        >
          <X size={18} />
        </button>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {incident && analysis && (
          <div className="rounded-2xl border border-dark-border bg-dark-card/70 p-4">
            <div className="flex items-center justify-between mb-3">
              <div>
                <h4 className="font-semibold">AI Root Cause</h4>
                <p className="text-xs text-gray-500">Analysis for selected incident</p>
              </div>
              {analysisLoading && <Loader size={18} className="animate-spin text-accent-blue" />}
            </div>
            <div className="grid gap-3">
              <div className="rounded-xl bg-dark-bg/80 p-3 border border-dark-border">
                <p className="text-xs uppercase tracking-wide text-gray-500">Service</p>
                <p className="mt-1 text-sm text-white">{analysis.analysis?.service || analysis.service || incident.service || incident.affected_services?.[0] || 'External Service'}</p>
              </div>
              <div className="rounded-xl bg-dark-bg/80 p-3 border border-dark-border">
                <p className="text-xs uppercase tracking-wide text-gray-500">Probable Root Cause</p>
                <p className="mt-1 text-sm leading-relaxed text-gray-200">{analysis.analysis?.probable_root_cause || analysis.analysis?.root_cause || analysis.root_cause || 'AI analysis will display here once the incident is processed.'}</p>
              </div>
              <div className="rounded-xl bg-dark-bg/80 p-3 border border-dark-border">
                <p className="text-xs uppercase tracking-wide text-gray-500">Confidence</p>
                <p className="mt-1 text-sm text-white">{analysis.analysis?.confidence_score ?? analysis.confidence_score ?? 'N/A'}%</p>
              </div>
              <div className="rounded-xl bg-dark-bg/80 p-3 border border-dark-border">
                <p className="text-xs uppercase tracking-wide text-gray-500">Recommended Fixes</p>
                <ul className="mt-2 list-disc list-inside text-sm text-gray-300">
                  {(analysis.analysis?.recommended_fixes || analysis.recommended_fixes || []).map((fix, idx) => (
                    <li key={idx}>{fix}</li>
                  ))}
                </ul>
              </div>
            </div>
          </div>
        )}
        {messages.map((msg, idx) => (
          <motion.div
            key={idx}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-xs px-4 py-2 rounded-lg ${
                msg.role === 'user'
                  ? 'bg-accent-blue/30 border border-accent-blue/50 text-blue-100'
                  : 'bg-dark-bg/50 border border-dark-border text-gray-200'
              }`}
            >
              <p className="text-sm">{msg.content}</p>
            </div>
          </motion.div>
        ))}
        {loading && (
          <div className="flex justify-start">
            <div className="bg-dark-bg/50 px-4 py-2 rounded-lg border border-dark-border">
              <Loader size={18} className="animate-spin text-accent-blue" />
            </div>
          </div>
        )}
      </div>

      {/* Input */}
      <div className="p-4 border-t border-dark-border bg-dark-card/50">
        <div className="flex gap-2">
          <input
            type="text"
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyPress={e => e.key === 'Enter' && handleSendMessage()}
            placeholder="Ask about this incident..."
            disabled={loading}
            className="flex-1 bg-dark-bg/50 border border-dark-border rounded-lg px-3 py-2 text-sm placeholder-gray-500 focus:outline-none focus:border-accent-blue transition-colors disabled:opacity-50"
          />
          <button
            type="button"
            onClick={handleSendMessage}
            disabled={loading || !input.trim()}
            className="p-2 bg-accent-blue/30 border border-accent-blue/50 rounded-lg hover:bg-accent-blue/50 transition-colors disabled:opacity-50"
          >
            <Send size={18} />
          </button>
        </div>
      </div>
    </motion.div>
  );
}

export default AIPanel;
