import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Dashboard from './pages/Dashboard';
import UploadProject from './pages/UploadProject';
import './App.css';

function App() {
  const [isConnected, setIsConnected] = useState(false);
  const API_ORIGIN = import.meta.env.VITE_API_ORIGIN || 'http://localhost:5000';

  useEffect(() => {
    // Simple health check
    const checkConnection = async () => {
      try {
        const response = await fetch(`${API_ORIGIN}/health`, {
          method: 'GET',
          headers: {
            'Content-Type': 'application/json',
          }
        });
        setIsConnected(response.ok);
      } catch (error) {
        setIsConnected(false);
      }
    };

    checkConnection();
    const interval = setInterval(checkConnection, 5000);
    return () => clearInterval(interval);
  }, [API_ORIGIN]);

  return (
    <Router>
      <div className="min-h-screen bg-gradient-to-br from-dark-bg via-dark-card to-dark-bg text-white">
        {!isConnected && (
          <div className="bg-red-900/50 border-b border-red-500/30 px-4 py-3 text-center">
            <p className="text-sm">
              ⚠️ Backend connection not available. Make sure the Flask server is running on{' '}
              <span className="font-semibold">{API_ORIGIN}</span>.
            </p>
          </div>
        )}
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/upload-project" element={<UploadProject />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;
