import React, { useEffect, useState } from 'react';
import { motion, useScroll, useTransform } from 'framer-motion';
import { Activity, Zap, Target, Brain, TrendingUp, Shield } from 'lucide-react';
import SplitScreenLayout from '../components/SplitScreenLayout';
import RealTimeMetrics from '../components/RealTimeMetrics';
import BiddingDemo from '../components/BiddingDemo';
import FeatureCard from '../components/FeatureCard';
import ScrollIndicator from '../components/ScrollIndicator';

const LandingPage: React.FC = () => {
  const { scrollYProgress } = useScroll();
  const opacity = useTransform(scrollYProgress, [0, 0.5], [1, 0]);
  const scale = useTransform(scrollYProgress, [0, 0.5], [1, 0.8]);

  const features = [
    {
      icon: <Brain className="w-8 h-8" />,
      title: "AI-Powered Bidding",
      description: "Advanced reinforcement learning algorithms optimize your bids in real-time for maximum ROI."
    },
    {
      icon: <Zap className="w-8 h-8" />,
      title: "Lightning Fast",
      description: "Sub-millisecond response times ensure you never miss a bidding opportunity."
    },
    {
      icon: <Target className="w-8 h-8" />,
      title: "Precision Targeting",
      description: "Multi-dimensional audience targeting with contextual feature analysis."
    },
    {
      icon: <Shield className="w-8 h-8" />,
      title: "Fraud Protection",
      description: "Built-in fraud detection and prevention systems protect your advertising budget."
    }
  ];

  return (
    <div className="min-h-screen text-white overflow-hidden">
      {/* Navigation */}
      <motion.nav
        className="glass-nav z-50"
        initial={{ y: -100 }}
        animate={{ y: 0 }}
        transition={{ duration: 0.8 }}
      >
        <div style={{
          maxWidth: '80rem',
          margin: '0 auto',
          padding: '0 1.5rem',
          display: 'flex',
          justifyContent: 'center',
          alignItems: 'center',
          width: '100%'
        }}>
          <div style={{
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            gap: '1rem'
          }}>
            <motion.h1
              className="font-bold"
              whileHover={{ scale: 1.05 }}
              style={{
                textAlign: 'center',
                fontSize: '4rem',
                color: '#06b6d4',
                textShadow: '0 0 30px rgba(6, 182, 212, 0.5), 0 0 60px rgba(6, 182, 212, 0.3)',
                fontWeight: '900',
                letterSpacing: '0.05em'
              }}
            >
              AuroraBid
            </motion.h1>
            <div style={{
              display: 'flex',
              gap: '3rem',
              justifyContent: 'center',
              alignItems: 'center'
            }}>
              <motion.a
                href="#features"
                className="font-bold"
                whileHover={{ scale: 1.1, y: -2 }}
                transition={{ duration: 0.2 }}
                style={{
                  fontSize: '1.75rem',
                  color: '#f59e0b',
                  textDecoration: 'none',
                  padding: '0.75rem 1.5rem',
                  background: 'linear-gradient(135deg, rgba(59, 130, 246, 0.3), rgba(147, 51, 234, 0.3))',
                  backdropFilter: 'blur(10px)',
                  borderRadius: '12px',
                  border: '2px solid rgba(255, 255, 255, 0.2)',
                  textShadow: '0 2px 10px rgba(245, 158, 11, 0.3)',
                  boxShadow: '0 8px 32px rgba(59, 130, 246, 0.3)',
                  transition: 'all 0.3s ease'
                }}
              >
                Features
              </motion.a>
              <motion.a
                href="#demo"
                className="font-bold"
                whileHover={{ scale: 1.1, y: -2 }}
                transition={{ duration: 0.2 }}
                style={{
                  fontSize: '1.75rem',
                  color: '#f59e0b',
                  textDecoration: 'none',
                  padding: '0.75rem 1.5rem',
                  background: 'linear-gradient(135deg, rgba(236, 72, 153, 0.3), rgba(168, 85, 247, 0.3))',
                  backdropFilter: 'blur(10px)',
                  borderRadius: '12px',
                  border: '2px solid rgba(255, 255, 255, 0.2)',
                  textShadow: '0 2px 10px rgba(245, 158, 11, 0.3)',
                  boxShadow: '0 8px 32px rgba(236, 72, 153, 0.3)',
                  transition: 'all 0.3s ease'
                }}
              >
                Demo
              </motion.a>
              <motion.a
                href="#analytics"
                className="font-bold"
                whileHover={{ scale: 1.1, y: -2 }}
                transition={{ duration: 0.2 }}
                style={{
                  fontSize: '1.75rem',
                  color: '#f59e0b',
                  textDecoration: 'none',
                  padding: '0.75rem 1.5rem',
                  background: 'linear-gradient(135deg, rgba(34, 197, 94, 0.3), rgba(59, 130, 246, 0.3))',
                  backdropFilter: 'blur(10px)',
                  borderRadius: '12px',
                  border: '2px solid rgba(255, 255, 255, 0.2)',
                  textShadow: '0 2px 10px rgba(245, 158, 11, 0.3)',
                  boxShadow: '0 8px 32px rgba(34, 197, 94, 0.3)',
                  transition: 'all 0.3s ease'
                }}
              >
                Analytics
              </motion.a>
            </div>
          </div>
        </div>
      </motion.nav>

      {/* Hero Section */}
      <motion.section
        className="relative min-h-screen"
        style={{ opacity, scale }}
      >
        <div style={{
          display: 'grid',
          gridTemplateColumns: '1fr 1fr',
          height: '100vh',
          width: '100%'
        }}>
          <motion.div
            style={{
              backgroundColor: 'rgba(20, 184, 166, 0.12)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              padding: '2rem'
            }}
            initial={{ x: -100, opacity: 0 }}
            animate={{ x: 0, opacity: 1 }}
            transition={{ duration: 1, delay: 0.5 }}
          >
            <div className="max-w-xl space-y-10">
              <div className="space-y-8">
                <motion.h1
                  className="text-5xl lg:text-6xl font-bold leading-tight"
                  initial={{ y: 50, opacity: 0 }}
                  animate={{ y: 0, opacity: 1 }}
                  transition={{ duration: 0.8, delay: 0.7 }}
                >
                  <span className="text-white">AI-Powered</span>
                  <br />
                  <span className="gradient-text-alt">Real-Time</span>
                  <br />
                  <span className="text-blue-200">Bidding</span>
                </motion.h1>
                <motion.p
                  className="text-xl text-gray-300 leading-relaxed font-light"
                  initial={{ y: 50, opacity: 0 }}
                  animate={{ y: 0, opacity: 1 }}
                  transition={{ duration: 0.8, delay: 0.9 }}
                >
                  Revolutionary reinforcement learning algorithms that optimize your advertising spend with unprecedented precision and speed.
                </motion.p>
              </div>

              <motion.div
                className="flex flex-col gap-4"
                initial={{ y: 50, opacity: 0 }}
                animate={{ y: 0, opacity: 1 }}
                transition={{ duration: 0.8, delay: 1.1 }}
              >
                <button className="glass-button text-lg font-semibold">
                  Start Free Trial
                </button>
                <button className="glass-button text-lg font-semibold border-2 border-white/20">
                  Watch Demo
                </button>
              </motion.div>

            </div>
          </motion.div>

          <motion.div
            style={{
              backgroundColor: 'rgba(251, 146, 60, 0.12)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              padding: '2rem',
              paddingTop: '8rem'
            }}
            initial={{ x: 100, opacity: 0 }}
            animate={{ x: 0, opacity: 1 }}
            transition={{ duration: 1, delay: 0.5 }}
          >
            <RealTimeMetrics />
          </motion.div>
        </div>

        <ScrollIndicator />
      </motion.section>

      {/* Features Section */}
      <motion.section
        id="features"
        className="py-24 px-6 lg:px-8"
        initial={{ opacity: 0 }}
        whileInView={{ opacity: 1 }}
        transition={{ duration: 1 }}
        viewport={{ once: true }}
      >
        <div className="max-w-7xl mx-auto">
          <div style={{
            width: '100%',
            display: 'flex',
            justifyContent: 'center',
            alignItems: 'center',
            marginBottom: '5rem'
          }}>
            <motion.div
              style={{
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                textAlign: 'center',
                width: '100%'
              }}
              initial={{ y: 50, opacity: 0 }}
              whileInView={{ y: 0, opacity: 1 }}
              transition={{ duration: 0.8 }}
              viewport={{ once: true }}
            >
              <motion.h3
                className="font-bold leading-tight"
                initial={{ scale: 0.8, opacity: 0 }}
                whileInView={{ scale: 1, opacity: 1 }}
                transition={{ duration: 1, delay: 0.2 }}
                viewport={{ once: true }}
                style={{
                  fontSize: '3.5rem',
                  color: '#06b6d4',
                  textShadow: '0 0 30px rgba(6, 182, 212, 0.5), 0 0 60px rgba(6, 182, 212, 0.3)',
                  fontWeight: '900',
                  letterSpacing: '0.02em',
                  textAlign: 'center',
                  marginBottom: '2rem'
                }}
              >
                Why Choose AuroraBid?
              </motion.h3>
              <motion.p
                className="font-light leading-relaxed"
                initial={{ y: 30, opacity: 0 }}
                whileInView={{ y: 0, opacity: 1 }}
                transition={{ duration: 0.8, delay: 0.4 }}
                viewport={{ once: true }}
                style={{
                  fontSize: '1.75rem',
                  color: '#f59e0b',
                  textShadow: '0 2px 10px rgba(245, 158, 11, 0.3)',
                  textAlign: 'center',
                  maxWidth: '60rem'
                }}
              >
                Cutting-edge technology meets advertising excellence
              </motion.p>
            </motion.div>
          </div>

          <div style={{
            display: 'grid',
            gridTemplateColumns: '1fr 1fr',
            gap: '3rem',
            width: '100%'
          }}>
            <motion.div
              style={{
                backgroundColor: 'rgba(20, 184, 166, 0.08)',
                padding: '2rem',
                borderRadius: '1rem'
              }}
              initial={{ x: -50, opacity: 0 }}
              whileInView={{ x: 0, opacity: 1 }}
              transition={{ duration: 0.8 }}
              viewport={{ once: true }}
            >
              <div className="grid grid-cols-1 gap-6">
                <motion.div
                  initial={{ y: 50, opacity: 0 }}
                  whileInView={{ y: 0, opacity: 1 }}
                  transition={{ duration: 0.6, delay: 0 * 0.1 }}
                  viewport={{ once: true }}
                >
                  <FeatureCard {...features[0]} />
                </motion.div>
                <motion.div
                  initial={{ y: 50, opacity: 0 }}
                  whileInView={{ y: 0, opacity: 1 }}
                  transition={{ duration: 0.6, delay: 1 * 0.1 }}
                  viewport={{ once: true }}
                >
                  <FeatureCard {...features[1]} />
                </motion.div>
              </div>
            </motion.div>

            <motion.div
              style={{
                backgroundColor: 'rgba(251, 146, 60, 0.08)',
                padding: '2rem',
                borderRadius: '1rem'
              }}
              initial={{ x: 50, opacity: 0 }}
              whileInView={{ x: 0, opacity: 1 }}
              transition={{ duration: 0.8 }}
              viewport={{ once: true }}
            >
              <div className="grid grid-cols-1 gap-6">
                <motion.div
                  initial={{ y: 50, opacity: 0 }}
                  whileInView={{ y: 0, opacity: 1 }}
                  transition={{ duration: 0.6, delay: 2 * 0.1 }}
                  viewport={{ once: true }}
                >
                  <FeatureCard {...features[2]} />
                </motion.div>
                <motion.div
                  initial={{ y: 50, opacity: 0 }}
                  whileInView={{ y: 0, opacity: 1 }}
                  transition={{ duration: 0.6, delay: 3 * 0.1 }}
                  viewport={{ once: true }}
                >
                  <FeatureCard {...features[3]} />
                </motion.div>
              </div>
            </motion.div>
          </div>
        </div>
      </motion.section>

      {/* Demo Section */}
      <motion.section
        id="demo"
        className="py-24 px-6 lg:px-8"
        initial={{ opacity: 0 }}
        whileInView={{ opacity: 1 }}
        transition={{ duration: 1 }}
        viewport={{ once: true }}
      >
        <div className="max-w-7xl mx-auto">
          <div style={{
            width: '100%',
            display: 'flex',
            justifyContent: 'center',
            alignItems: 'center',
            marginBottom: '5rem'
          }}>
            <motion.div
              style={{
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                textAlign: 'center',
                width: '100%'
              }}
              initial={{ y: 50, opacity: 0 }}
              whileInView={{ y: 0, opacity: 1 }}
              transition={{ duration: 0.8 }}
              viewport={{ once: true }}
            >
              <motion.h3
                className="font-bold leading-tight"
                initial={{ scale: 0.8, opacity: 0 }}
                whileInView={{ scale: 1, opacity: 1 }}
                transition={{ duration: 1, delay: 0.2 }}
                viewport={{ once: true }}
                style={{
                  fontSize: '3.5rem',
                  color: '#06b6d4',
                  textShadow: '0 0 30px rgba(6, 182, 212, 0.5), 0 0 60px rgba(6, 182, 212, 0.3)',
                  fontWeight: '900',
                  letterSpacing: '0.02em',
                  textAlign: 'center',
                  marginBottom: '2rem'
                }}
              >
                See It In Action
              </motion.h3>
              <motion.p
                className="font-light leading-relaxed"
                initial={{ y: 30, opacity: 0 }}
                whileInView={{ y: 0, opacity: 1 }}
                transition={{ duration: 0.8, delay: 0.4 }}
                viewport={{ once: true }}
                style={{
                  fontSize: '1.75rem',
                  color: '#f59e0b',
                  textShadow: '0 2px 10px rgba(245, 158, 11, 0.3)',
                  textAlign: 'center',
                  maxWidth: '60rem'
                }}
              >
                Watch our AI algorithms optimize bids in real-time
              </motion.p>
            </motion.div>
          </div>

          <div style={{
            display: 'grid',
            gridTemplateColumns: '1fr 1fr',
            gap: '3rem',
            width: '100%'
          }}>
            <motion.div
              style={{
                backgroundColor: 'rgba(20, 184, 166, 0.08)',
                padding: '2rem',
                borderRadius: '1rem'
              }}
              initial={{ x: -50, opacity: 0 }}
              whileInView={{ x: 0, opacity: 1 }}
              transition={{ duration: 0.8 }}
              viewport={{ once: true }}
            >
              <div className="space-y-8">
                <div>
                  <h4 className="text-3xl font-bold text-white mb-4">AI-Powered Intelligence</h4>
                  <p className="text-lg text-gray-300 leading-relaxed">
                    Our advanced reinforcement learning algorithms analyze thousands of data points in real-time to make optimal bidding decisions.
                  </p>
                </div>
                <div className="space-y-4">
                  <div className="glass-card">
                    <h5 className="text-xl font-semibold text-blue-400 mb-3">Real-Time Analysis</h5>
                    <ul className="space-y-2 text-gray-300">
                      <li>• Competitor behavior patterns</li>
                      <li>• User context and intent</li>
                      <li>• Market conditions</li>
                      <li>• Budget optimization</li>
                    </ul>
                  </div>
                  <div className="glass-card">
                    <h5 className="text-xl font-semibold text-green-400 mb-3">Performance Metrics</h5>
                    <div className="grid grid-cols-2 gap-4 text-center">
                      <div>
                        <div className="text-2xl font-bold text-green-400">94%</div>
                        <div className="text-sm text-gray-400">Win Rate</div>
                      </div>
                      <div>
                        <div className="text-2xl font-bold text-blue-400">2.3x</div>
                        <div className="text-sm text-gray-400">ROI Boost</div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </motion.div>

            <motion.div
              style={{
                backgroundColor: 'rgba(251, 146, 60, 0.08)',
                padding: '2rem',
                borderRadius: '1rem'
              }}
              initial={{ x: 50, opacity: 0 }}
              whileInView={{ x: 0, opacity: 1 }}
              transition={{ duration: 0.8 }}
              viewport={{ once: true }}
            >
              <BiddingDemo />
            </motion.div>
          </div>
        </div>
      </motion.section>
    </div>
  );
};

export default LandingPage;