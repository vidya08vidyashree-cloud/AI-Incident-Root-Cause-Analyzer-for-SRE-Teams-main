import React from 'react';
import { motion } from 'framer-motion';
import { Bell, Settings } from 'lucide-react';

function Navbar({ onBellClick, onSettingsClick }) {
  return (
    <nav className="bg-dark-card/40 backdrop-blur-md border-b border-dark-border sticky top-0 z-50">
      <div className="px-6 py-4 flex justify-between items-center">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 bg-gradient-to-br from-accent-blue to-accent-purple rounded-lg flex items-center justify-center">
            <span className="text-white font-bold text-sm">RP</span>
          </div>
          <h1 className="text-xl font-bold bg-gradient-to-r from-accent-blue to-accent-purple bg-clip-text text-transparent">
            RootPilot AI
          </h1>
        </div>

        <div className="flex items-center gap-4">
          {/* Status Indicator */}
          <div className="flex items-center gap-2 px-3 py-2 bg-dark-bg/50 rounded-lg">
            <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
            <span className="text-sm text-gray-400">All Systems Operational</span>
          </div>

          {/* Icons */}
          <motion.button
            type="button"
            onClick={onBellClick}
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.95 }}
            className="p-2 hover:bg-dark-border rounded-lg transition-colors relative"
          >
            <Bell size={20} />
            <motion.div
              className="absolute top-1 right-1 w-2 h-2 bg-accent-red rounded-full"
              animate={{ scale: [1, 1.2, 1] }}
              transition={{ duration: 1, repeat: Infinity }}
            />
          </motion.button>

          <motion.button
            type="button"
            onClick={onSettingsClick}
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.95 }}
            className="p-2 hover:bg-dark-border rounded-lg transition-colors"
          >
            <Settings size={20} />
          </motion.button>
        </div>
      </div>
    </nav>
  );
}

export default Navbar;
