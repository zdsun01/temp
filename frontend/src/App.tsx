import React from 'react';
import { motion } from 'framer-motion';
import LandingPage from './pages/LandingPage';
import './styles/glassmorphism.css';

function App() {
  return (
    <motion.div
      className="App"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 1 }}
    >
      <LandingPage />
    </motion.div>
  );
}

export default App;