'use client'

import { motion } from 'framer-motion'
import { Link, Zap, TrendingUp } from 'lucide-react'

const steps = [
  {
    number: '01',
    icon: Link,
    title: 'Connect',
    description: 'Connect your business profile and define your target audience. Our AI learns your ideal customer profile.',
  },
  {
    number: '02',
    icon: Zap,
    title: 'Automate',
    description: 'Set up your campaigns and let our AI handle lead generation, outreach, and follow-ups automatically.',
  },
  {
    number: '03',
    icon: TrendingUp,
    title: 'Grow',
    description: 'Watch your pipeline fill with qualified leads and your revenue grow with minimal effort on your part.',
  },
]

export default function HowItWorks() {
  return (
    <section className="py-20 bg-white">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
          viewport={{ once: true }}
          className="text-center mb-16"
        >
          <h2 className="text-3xl md:text-4xl font-bold text-gray-900 mb-4">
            How it works
          </h2>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            Get started in minutes and see results in days. Our simple 3-step process 
            makes marketing automation accessible to everyone.
          </p>
        </motion.div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-12">
          {steps.map((step, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.8, delay: index * 0.2 }}
              viewport={{ once: true }}
              className="text-center relative"
            >
              {/* Connection Line */}
              {index < steps.length - 1 && (
                <div className="hidden md:block absolute top-16 left-1/2 w-full h-0.5 bg-gray-200 transform translate-x-1/2" />
              )}
              
              <div className="relative z-10">
                <div className="w-32 h-32 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-6">
                  <step.icon className="w-16 h-16 text-blue-600" />
                </div>
                
                <div className="text-6xl font-bold text-blue-100 mb-4">
                  {step.number}
                </div>
                
                <h3 className="text-2xl font-semibold text-gray-900 mb-4">
                  {step.title}
                </h3>
                
                <p className="text-gray-600 leading-relaxed">
                  {step.description}
                </p>
              </div>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  )
}
