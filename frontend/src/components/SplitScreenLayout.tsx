import React from 'react';
import { motion } from 'framer-motion';

interface SplitScreenLayoutProps {
  leftContent: React.ReactNode;
  rightContent: React.ReactNode;
  className?: string;
}

const SplitScreenLayout: React.FC<SplitScreenLayoutProps> = ({
  leftContent,
  rightContent,
  className = ""
}) => {
  return (
    <div className={`w-full max-w-7xl mx-auto px-4 lg:px-8 ${className}`}>
      <div className="flex flex-col lg:flex-row items-center justify-between min-h-screen gap-8 lg:gap-12">
        {/* Left Side */}
        <motion.div
          className="w-full lg:w-1/2 flex flex-col justify-center space-y-6"
          initial={{ x: -50, opacity: 0 }}
          animate={{ x: 0, opacity: 1 }}
          transition={{ duration: 0.8 }}
        >
          {leftContent}
        </motion.div>

        {/* Right Side */}
        <motion.div
          className="w-full lg:w-1/2 flex justify-center items-center"
          initial={{ x: 50, opacity: 0 }}
          animate={{ x: 0, opacity: 1 }}
          transition={{ duration: 0.8, delay: 0.2 }}
        >
          {rightContent}
        </motion.div>
      </div>
    </div>
  );
};

export default SplitScreenLayout;