import React from 'react';
import { motion } from 'framer-motion';

interface FeatureCardProps {
  icon: React.ReactNode;
  title: string;
  description: string;
}

const FeatureCard: React.FC<FeatureCardProps> = ({ icon, title, description }) => {
  return (
    <motion.div
      className="glass-card h-full text-center"
      whileHover={{ y: -3 }}
      transition={{ duration: 0.3 }}
    >
      <motion.div
        className="text-blue-400 mb-6 flex justify-center"
        whileHover={{ scale: 1.1, rotate: 5 }}
        transition={{ duration: 0.3 }}
      >
        {icon}
      </motion.div>

      <h4 className="text-2xl font-bold mb-4 text-white">{title}</h4>

      <p className="text-gray-300 leading-relaxed font-light text-lg">{description}</p>

      <motion.div
        className="mt-6 w-16 h-1 bg-gradient-to-r from-blue-400 to-purple-400 rounded-full mx-auto"
        initial={{ width: 0 }}
        whileInView={{ width: 64 }}
        transition={{ duration: 0.8, delay: 0.2 }}
        viewport={{ once: true }}
      />
    </motion.div>
  );
};

export default FeatureCard;