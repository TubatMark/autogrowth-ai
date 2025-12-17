/** @type {import('next').NextConfig} */
const nextConfig = {
  output: 'standalone',
  experimental: {
    serverComponentsExternalPackages: ['@tanstack/react-query'],
  },
  images: {
    domains: ['localhost'],
  },
}

module.exports = nextConfig
