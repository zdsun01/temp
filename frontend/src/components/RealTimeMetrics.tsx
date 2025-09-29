import React, { useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, ResponsiveContainer, AreaChart, Area } from 'recharts';
import { TrendingUp, Activity, DollarSign, Target } from 'lucide-react';

interface MetricData {
  time: string;
  bids: number;
  wins: number;
  spend: number;
  roi: number;
}

const RealTimeMetrics: React.FC = () => {
  const [data, setData] = useState<MetricData[]>([]);
  const [currentMetrics, setCurrentMetrics] = useState({
    activeCampaigns: 247,
    totalBids: 1234567,
    winRate: 23.4,
    avgCost: 0.85
  });

  useEffect(() => {
    // Generate initial data
    const initialData = Array.from({ length: 10 }, (_, i) => ({
      time: `${10 - i}m`,
      bids: Math.floor(Math.random() * 1000) + 500,
      wins: Math.floor(Math.random() * 300) + 100,
      spend: Math.floor(Math.random() * 500) + 200,
      roi: Math.random() * 5 + 1
    }));
    setData(initialData);

    // Simulate real-time updates
    const interval = setInterval(() => {
      setData(prevData => {
        const newData = [...prevData.slice(1)];
        newData.push({
          time: 'now',
          bids: Math.floor(Math.random() * 1000) + 500,
          wins: Math.floor(Math.random() * 300) + 100,
          spend: Math.floor(Math.random() * 500) + 200,
          roi: Math.random() * 5 + 1
        });
        return newData;
      });

      // Update current metrics
      setCurrentMetrics(prev => ({
        activeCampaigns: prev.activeCampaigns + Math.floor(Math.random() * 3) - 1,
        totalBids: prev.totalBids + Math.floor(Math.random() * 100) + 50,
        winRate: Math.max(15, Math.min(35, prev.winRate + (Math.random() - 0.5) * 2)),
        avgCost: Math.max(0.5, Math.min(1.5, prev.avgCost + (Math.random() - 0.5) * 0.1))
      }));
    }, 2000);

    return () => clearInterval(interval);
  }, []);

  const MetricCard = ({ icon, title, value, change, color }: any) => (
    <motion.div
      className="glass-card space-y-3"
      whileHover={{ scale: 1.02 }}
      transition={{ duration: 0.2 }}
    >
      <div className="flex items-center justify-between">
        <div className={`text-${color}-400`}>{icon}</div>
        <motion.div
          className={`text-sm px-3 py-1 rounded-full bg-${color}-400/20 text-${color}-300 font-medium`}
          initial={{ scale: 0 }}
          animate={{ scale: 1 }}
          transition={{ duration: 0.3 }}
        >
          {change}
        </motion.div>
      </div>
      <div className="space-y-2">
        <h4 className="text-sm text-gray-300 uppercase tracking-wider font-medium">{title}</h4>
        <motion.div
          className={`text-2xl font-bold text-${color}-400`}
          key={value}
          initial={{ y: 10, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ duration: 0.3 }}
        >
          {typeof value === 'number' ? value.toLocaleString() : value}
        </motion.div>
      </div>
    </motion.div>
  );

  return (
    <motion.div
      className="glass-panel p-6 space-y-6 max-w-lg"
      initial={{ scale: 0.9, opacity: 0 }}
      animate={{ scale: 1, opacity: 1 }}
      transition={{ duration: 0.8 }}
    >
      {/* Header */}
      <div className="flex items-center space-x-3">
        <motion.div
          className="w-3 h-3 bg-green-400 rounded-full"
          animate={{ scale: [1, 1.2, 1] }}
          transition={{ duration: 2, repeat: Infinity }}
        />
        <h3 className="text-xl font-bold text-white">Real-Time Analytics</h3>
      </div>

      {/* Metric Cards Grid */}
      <div className="grid grid-cols-2 gap-3">
        <MetricCard
          icon={<Activity className="w-4 h-4" />}
          title="Active Campaigns"
          value={currentMetrics.activeCampaigns}
          change="+12"
          color="blue"
        />
        <MetricCard
          icon={<TrendingUp className="w-4 h-4" />}
          title="Total Bids"
          value={currentMetrics.totalBids}
          change="+5.2%"
          color="green"
        />
        <MetricCard
          icon={<Target className="w-4 h-4" />}
          title="Win Rate"
          value={`${currentMetrics.winRate.toFixed(1)}%`}
          change="+1.3%"
          color="purple"
        />
        <MetricCard
          icon={<DollarSign className="w-4 h-4" />}
          title="Avg Cost"
          value={`$${currentMetrics.avgCost.toFixed(2)}`}
          change="-8.5%"
          color="yellow"
        />
      </div>

      {/* Chart */}
      <div className="space-y-4">
        <h4 className="text-lg font-bold text-white">Bid Performance</h4>
        <div className="h-32">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={data}>
              <defs>
                <linearGradient id="colorBids" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#667eea" stopOpacity={0.8}/>
                  <stop offset="95%" stopColor="#667eea" stopOpacity={0.1}/>
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#ffffff20" />
              <XAxis
                dataKey="time"
                axisLine={false}
                tickLine={false}
                tick={{ fontSize: 10, fill: '#9ca3af' }}
              />
              <YAxis hide />
              <Area
                type="monotone"
                dataKey="bids"
                stroke="#667eea"
                strokeWidth={2}
                fillOpacity={1}
                fill="url(#colorBids)"
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Live Feed */}
      <div className="space-y-3">
        <h4 className="text-lg font-bold text-white">Live Activity</h4>
        <div className="space-y-2 max-h-20 overflow-hidden">
          <AnimatePresence>
            {['Campaign #342 won bid', 'New advertiser joined', 'Bid optimization complete'].map((activity, index) => (
              <motion.div
                key={index}
                className="text-xs text-gray-400 flex items-center space-x-2"
                initial={{ x: -20, opacity: 0 }}
                animate={{ x: 0, opacity: 1 }}
                exit={{ x: 20, opacity: 0 }}
                transition={{ duration: 0.3 }}
              >
                <div className="w-1 h-1 bg-blue-400 rounded-full" />
                <span>{activity}</span>
              </motion.div>
            ))}
          </AnimatePresence>
        </div>
      </div>
    </motion.div>
  );
};

export default RealTimeMetrics;