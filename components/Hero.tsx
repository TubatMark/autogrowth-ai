'use client'

import { motion } from 'framer-motion'
import { ArrowRight, Play } from 'lucide-react'

export default function Hero() {
  return (
    <section className="relative min-h-screen flex items-center justify-center bg-white overflow-hidden">
      {/* Background Pattern */}
      <div className="absolute inset-0 bg-gradient-to-br from-blue-50 to-indigo-100 opacity-50" />
      
      {/* Animated Background Elements */}
      <div className="absolute inset-0 overflow-hidden">
        <div className="absolute -top-40 -right-40 w-80 h-80 bg-blue-200 rounded-full mix-blend-multiply filter blur-xl opacity-70 animate-blob" />
        <div className="absolute -bottom-40 -left-40 w-80 h-80 bg-purple-200 rounded-full mix-blend-multiply filter blur-xl opacity-70 animate-blob animation-delay-2000" />
        <div className="absolute top-40 left-40 w-80 h-80 bg-pink-200 rounded-full mix-blend-multiply filter blur-xl opacity-70 animate-blob animation-delay-4000" />
      </div>

      <div className="relative z-10 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
        >
          <h1 className="text-4xl md:text-6xl lg:text-7xl font-bold text-gray-900 mb-6">
            Automate Your Marketing.
            <span className="block text-blue-600">Book More Clients.</span>
          </h1>
          
          <p className="text-xl md:text-2xl text-gray-600 mb-8 max-w-3xl mx-auto leading-relaxed">
            An AI-powered autonomous marketing assistant that finds leads, sends outreach, and books meetings for you.
          </p>

          <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              className="bg-blue-600 text-white px-8 py-4 rounded-lg text-lg font-semibold hover:bg-blue-700 transition-colors flex items-center gap-2 shadow-lg"
            >
              Get Started Free
              <ArrowRight className="w-5 h-5" />
            </motion.button>
            
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              className="bg-white text-gray-900 px-8 py-4 rounded-lg text-lg font-semibold border-2 border-gray-300 hover:border-gray-400 transition-colors flex items-center gap-2 shadow-lg"
            >
              <Play className="w-5 h-5" />
              Watch Demo
            </motion.button>
          </div>

          <p className="text-sm text-gray-500 mt-4">
            No credit card required • 14-day free trial
          </p>
        </motion.div>

        {/* Abstract Tech Illustration */}
        <motion.div
          initial={{ opacity: 0, scale: 0.8 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 1, delay: 0.3 }}
          className="mt-16 relative"
        >
          <div className="relative w-full max-w-4xl mx-auto">
            {/* Floating Cards */}
            <div className="absolute top-0 left-0 w-32 h-20 bg-white rounded-lg shadow-lg border border-gray-200 animate-float">
              <div className="p-4">
                <div className="w-8 h-8 bg-green-100 rounded-lg mb-2" />
                <div className="text-xs text-gray-600">AI Lead Gen</div>
              </div>
            </div>
            
            <div className="absolute top-8 right-0 w-32 h-20 bg-white rounded-lg shadow-lg border border-gray-200 animate-float animation-delay-1000">
              <div className="p-4">
                <div className="w-8 h-8 bg-blue-100 rounded-lg mb-2" />
                <div className="text-xs text-gray-600">Auto Outreach</div>
              </div>
            </div>
            
            <div className="absolute bottom-0 left-1/2 transform -translate-x-1/2 w-32 h-20 bg-white rounded-lg shadow-lg border border-gray-200 animate-float animation-delay-2000">
              <div className="p-4">
                <div className="w-8 h-8 bg-purple-100 rounded-lg mb-2" />
                <div className="text-xs text-gray-600">Smart Follow-ups</div>
              </div>
            </div>

            {/* Central Dashboard Mockup */}
            <div className="bg-white rounded-2xl shadow-2xl border border-gray-200 p-8 mx-auto max-w-2xl">
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <div className="w-3 h-3 bg-red-400 rounded-full" />
                  <div className="w-3 h-3 bg-yellow-400 rounded-full" />
                  <div className="w-3 h-3 bg-green-400 rounded-full" />
                </div>
                
                <div className="space-y-3">
                  <div className="h-4 bg-gray-200 rounded w-3/4" />
                  <div className="h-4 bg-gray-200 rounded w-1/2" />
                  <div className="grid grid-cols-3 gap-4 mt-6">
                    <div className="h-16 bg-blue-100 rounded-lg" />
                    <div className="h-16 bg-green-100 rounded-lg" />
                    <div className="h-16 bg-purple-100 rounded-lg" />
                  </div>
                </div>
              </div>
            </div>
          </div>
        </motion.div>
      </div>
    </section>
  )
}
