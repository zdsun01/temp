import React, { useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { LineChart, Line, XAxis, YAxis, ResponsiveContainer, ReferenceLine } from 'recharts';
import { Play, Pause, RotateCcw, Zap, TrendingUp } from 'lucide-react';

interface BidData {
  time: number;
  currentBid: number;
  competitorBid: number;
  optimalBid: number;
  winProbability: number;
}

const BiddingDemo: React.FC = () => {
  const [isPlaying, setIsPlaying] = useState(false);
  const [data, setData] = useState<BidData[]>([]);
  const [currentStep, setCurrentStep] = useState(0);
  const [metrics, setMetrics] = useState({
    totalBids: 0,
    wins: 0,
    spend: 0,
    roi: 0
  });

  // Generate demo data
  const generateData = () => {
    const newData: BidData[] = [];
    for (let i = 0; i < 50; i++) {
      const basePrice = 0.8 + Math.sin(i * 0.1) * 0.3;
      newData.push({
        time: i,
        currentBid: basePrice + Math.random() * 0.4,
        competitorBid: basePrice + Math.random() * 0.5,
        optimalBid: basePrice + Math.random() * 0.2,
        winProbability: 60 + Math.sin(i * 0.15) * 30 + Math.random() * 10
      });
    }
    return newData;
  };

  useEffect(() => {
    setData(generateData());
  }, []);

  useEffect(() => {
    let interval: NodeJS.Timeout;

    if (isPlaying && currentStep < data.length - 1) {
      interval = setInterval(() => {
        setCurrentStep(prev => prev + 1);
        setMetrics(prev => ({
          totalBids: prev.totalBids + 1,
          wins: prev.wins + (Math.random() > 0.3 ? 1 : 0),
          spend: prev.spend + (0.5 + Math.random() * 1),
          roi: 1.8 + Math.random() * 1.5
        }));
      }, 150);
    } else if (currentStep >= data.length - 1) {
      setIsPlaying(false);
    }

    return () => clearInterval(interval);
  }, [isPlaying, currentStep, data.length]);

  const handlePlayPause = () => {
    setIsPlaying(!isPlaying);
  };

  const handleReset = () => {
    setIsPlaying(false);
    setCurrentStep(0);
    setData(generateData());
    setMetrics({ totalBids: 0, wins: 0, spend: 0, roi: 0 });
  };

  const visibleData = data.slice(Math.max(0, currentStep - 20), currentStep + 1);
  const currentPoint = data[currentStep];

  return (
    <motion.div
      className="glass-panel p-8 max-w-4xl mx-auto"
      initial={{ y: 50, opacity: 0 }}
      whileInView={{ y: 0, opacity: 1 }}
      transition={{ duration: 0.8 }}
      viewport={{ once: true }}
    >
      {/* Header */}
      <div className="flex items-center justify-between mb-8">
        <div className="text-center w-full lg:text-left">
          <h3 className="text-3xl lg:text-4xl font-bold text-white mb-4">AI Bidding Simulation</h3>
          <p className="text-xl text-gray-300">Watch our algorithms optimize bids in real-time</p>
        </div>

        <div className="flex items-center space-x-4">
          <motion.button
            className="glass-button p-3 rounded-full"
            onClick={handleReset}
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            <RotateCcw className="w-5 h-5" />
          </motion.button>
          <motion.button
            className="glass-button p-4 rounded-full"
            onClick={handlePlayPause}
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            {isPlaying ? <Pause className="w-6 h-6" /> : <Play className="w-6 h-6" />}
          </motion.button>
        </div>
      </div>

      {/* Metrics */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-6 mb-12">
        <motion.div
          className="glass-card text-center"
          animate={{ scale: metrics.totalBids > 0 ? [1, 1.05, 1] : 1 }}
          transition={{ duration: 0.3 }}
        >
          <div className="text-3xl font-bold text-blue-400">{metrics.totalBids}</div>
          <div className="text-base text-gray-300 mt-2 font-medium">Total Bids</div>
        </motion.div>
        <motion.div
          className="glass-card text-center"
          animate={{ scale: metrics.wins > 0 ? [1, 1.05, 1] : 1 }}
          transition={{ duration: 0.3 }}
        >
          <div className="text-3xl font-bold text-green-400">{metrics.wins}</div>
          <div className="text-base text-gray-300 mt-2 font-medium">Wins</div>
        </motion.div>
        <motion.div
          className="glass-card text-center"
        >
          <div className="text-3xl font-bold text-yellow-400">${metrics.spend.toFixed(2)}</div>
          <div className="text-base text-gray-300 mt-2 font-medium">Spend</div>
        </motion.div>
        <motion.div
          className="glass-card text-center"
        >
          <div className="text-3xl font-bold text-purple-400">{metrics.roi.toFixed(1)}x</div>
          <div className="text-base text-gray-300 mt-2 font-medium">ROI</div>
        </motion.div>
      </div>

      {/* Chart */}
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h4 className="text-2xl font-bold text-white">Bidding Strategy</h4>
          {currentPoint && (
            <div className="flex items-center space-x-4 text-sm">
              <div className="flex items-center space-x-2">
                <div className="w-3 h-3 bg-blue-400 rounded-full" />
                <span className="text-gray-300">Our Bid: ${currentPoint.currentBid.toFixed(2)}</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="w-3 h-3 bg-red-400 rounded-full" />
                <span className="text-gray-300">Competitor: ${currentPoint.competitorBid.toFixed(2)}</span>
              </div>
            </div>
          )}
        </div>

        <div className="h-64 glass-card p-4">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={visibleData}>
              <XAxis
                dataKey="time"
                axisLine={false}
                tickLine={false}
                tick={{ fontSize: 10, fill: '#9ca3af' }}
              />
              <YAxis
                axisLine={false}
                tickLine={false}
                tick={{ fontSize: 10, fill: '#9ca3af' }}
                domain={['dataMin - 0.1', 'dataMax + 0.1']}
              />
              <Line
                type="monotone"
                dataKey="currentBid"
                stroke="#60a5fa"
                strokeWidth={3}
                dot={false}
                strokeDasharray={isPlaying ? "0" : "5 5"}
              />
              <Line
                type="monotone"
                dataKey="competitorBid"
                stroke="#f87171"
                strokeWidth={2}
                dot={false}
                strokeDasharray="3 3"
              />
              <Line
                type="monotone"
                dataKey="optimalBid"
                stroke="#34d399"
                strokeWidth={2}
                dot={false}
                strokeOpacity={0.6}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Current Status */}
      <AnimatePresence>
        {currentPoint && (
          <motion.div
            className="mt-6 glass-card p-6"
            initial={{ y: 20, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            exit={{ y: -20, opacity: 0 }}
            transition={{ duration: 0.3 }}
          >
            <div className="flex items-center justify-between">
              <div className="space-y-2">
                <div className="flex items-center space-x-2">
                  <Zap className="w-5 h-5 text-yellow-400" />
                  <span className="text-white font-medium">AI Decision Making</span>
                </div>
                <p className="text-gray-300 text-sm">
                  Analyzing competitor behavior, user context, and budget constraints...
                </p>
              </div>

              <div className="text-right">
                <div className="text-2xl font-bold text-white">
                  {currentPoint.winProbability.toFixed(0)}%
                </div>
                <div className="text-sm text-gray-400">Win Probability</div>
              </div>
            </div>

            <div className="mt-4 flex space-x-4">
              <div className="flex-1">
                <div className="flex justify-between text-sm mb-1">
                  <span className="text-gray-400">Optimization</span>
                  <span className="text-green-400">94%</span>
                </div>
                <div className="w-full bg-gray-700 rounded-full h-2">
                  <motion.div
                    className="bg-gradient-to-r from-green-400 to-blue-400 h-2 rounded-full"
                    initial={{ width: 0 }}
                    animate={{ width: "94%" }}
                    transition={{ duration: 1 }}
                  />
                </div>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Legend */}
      <div className="mt-6 flex flex-wrap justify-center gap-6 text-sm">
        <div className="flex items-center space-x-2">
          <div className="w-3 h-3 bg-blue-400 rounded-full" />
          <span className="text-gray-300">AuroraBid AI</span>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-3 h-3 bg-red-400 rounded-full" />
          <span className="text-gray-300">Competitor Average</span>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-3 h-3 bg-green-400 rounded-full" />
          <span className="text-gray-300">Theoretical Optimal</span>
        </div>
      </div>
    </motion.div>
  );
};

export default BiddingDemo;