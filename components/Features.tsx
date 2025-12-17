'use client'

import { motion } from 'framer-motion'
import { Users, Mail, TrendingUp, BarChart3 } from 'lucide-react'

const features = [
  {
    icon: Users,
    title: 'AI Lead Generation',
    description: 'Automatically find and qualify leads using advanced AI algorithms that analyze your target market and identify high-value prospects.',
  },
  {
    icon: Mail,
    title: 'Automated Outreach',
    description: 'Send personalized emails at scale with AI-generated content that adapts to each prospect and increases engagement rates.',
  },
  {
    icon: TrendingUp,
    title: 'Smart Follow-Ups',
    description: 'Never miss an opportunity with intelligent follow-up sequences that adapt based on prospect behavior and engagement.',
  },
  {
    icon: BarChart3,
    title: 'Weekly Reports',
    description: 'Get detailed insights into your campaign performance with comprehensive analytics and actionable recommendations.',
  },
]

export default function Features() {
  return (
    <section className="py-20 bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
          viewport={{ once: true }}
          className="text-center mb-16"
        >
          <h2 className="text-3xl md:text-4xl font-bold text-gray-900 mb-4">
            Everything you need to scale your business
          </h2>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            Our AI-powered platform handles the entire lead generation and outreach process, 
            so you can focus on closing deals and growing your business.
          </p>
        </motion.div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
          {features.map((feature, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.8, delay: index * 0.1 }}
              viewport={{ once: true }}
              className="bg-white p-8 rounded-xl shadow-lg hover:shadow-xl transition-shadow duration-300 group"
            >
              <div className="w-16 h-16 bg-blue-100 rounded-lg flex items-center justify-center mb-6 group-hover:bg-blue-200 transition-colors">
                <feature.icon className="w-8 h-8 text-blue-600" />
              </div>
              
              <h3 className="text-xl font-semibold text-gray-900 mb-4">
                {feature.title}
              </h3>
              
              <p className="text-gray-600 leading-relaxed">
                {feature.description}
              </p>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  )
}
