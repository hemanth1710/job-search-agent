import { useQuery } from '@tanstack/react-query'
import { getStats, getLlmUsage } from '../services/api'
import { Search, Briefcase, Calendar, Trophy, TrendingUp, ArrowRight, Activity, ExternalLink } from 'lucide-react'
import { Link } from 'react-router-dom'

const STAT_CARDS = [
  { key: 'total', label: 'Total Tracked', icon: Briefcase, color: 'text-indigo-400', bg: 'bg-indigo-500/10' },
  { key: 'applied', label: 'Applied', icon: TrendingUp, color: 'text-blue-400', bg: 'bg-blue-500/10' },
  { key: 'interview', label: 'Interviews', icon: Calendar, color: 'text-yellow-400', bg: 'bg-yellow-500/10' },
  { key: 'offer', label: 'Offers', icon: Trophy, color: 'text-green-400', bg: 'bg-green-500/10' },
]

export default function DashboardPage() {
  const { data: stats, isLoading } = useQuery({
    queryKey: ['stats'],
    queryFn: getStats,
    refetchInterval: 10000,
  })

  const { data: llmUsage } = useQuery({
    queryKey: ['llmUsage'],
    queryFn: getLlmUsage,
    refetchInterval: 10000,
  })

  return (
    <div className="p-6 max-w-5xl mx-auto">
      <div className="mb-8">
        <h2 className="text-2xl font-bold text-white mb-1">Dashboard</h2>
        <p className="text-gray-400 text-sm">Your job search overview &amp; LLM Gateway telemetry</p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        {STAT_CARDS.map(({ key, label, icon: Icon, color, bg }) => (
          <div key={key} className="bg-gray-900 border border-gray-800 rounded-xl p-5">
            <div className={`inline-flex p-2.5 rounded-lg ${bg} mb-3`}>
              <Icon size={20} className={color} />
            </div>
            <div className="text-3xl font-bold text-white mb-1">
              {isLoading ? '—' : (stats?.[key] ?? 0)}
            </div>
            <div className="text-sm text-gray-400">{label}</div>
          </div>
        ))}
      </div>

      {/* LLM Gateway Usage Card */}
      {llmUsage?.gateway_enabled && (
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-6 mb-6">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <div className="p-2 bg-purple-500/10 rounded-lg">
                <Activity size={18} className="text-purple-400" />
              </div>
              <div>
                <h3 className="font-semibold text-white">LLM Gateway Usage (LiteLLM)</h3>
                <p className="text-xs text-gray-400">Live token &amp; cost telemetry across LangGraph nodes</p>
              </div>
            </div>
            <a
              href={llmUsage.gateway_ui_url || 'http://localhost:4000/ui'}
              target="_blank"
              rel="noopener noreferrer"
              className="text-xs text-purple-400 hover:text-purple-300 flex items-center gap-1 border border-purple-500/30 rounded-lg px-2.5 py-1.5"
            >
              Gateway UI <ExternalLink size={12} />
            </a>
          </div>

          <div className="grid grid-cols-3 gap-4 mb-4">
            <div className="bg-gray-800/60 rounded-lg p-3">
              <div className="text-xs text-gray-400">LLM Calls</div>
              <div className="text-xl font-bold text-white mt-0.5">{llmUsage.total_requests ?? 0}</div>
            </div>
            <div className="bg-gray-800/60 rounded-lg p-3">
              <div className="text-xs text-gray-400">Total Tokens</div>
              <div className="text-xl font-bold text-white mt-0.5">
                {(llmUsage.total_tokens ?? 0).toLocaleString()}
              </div>
            </div>
            <div className="bg-gray-800/60 rounded-lg p-3">
              <div className="text-xs text-gray-400">Est. Spend (USD)</div>
              <div className="text-xl font-bold text-green-400 mt-0.5">
                ${(llmUsage.total_spend_usd ?? 0).toFixed(5)}
              </div>
            </div>
          </div>

          {llmUsage.by_node && Object.keys(llmUsage.by_node).length > 0 && (
            <div className="flex flex-wrap gap-2">
              {Object.entries(llmUsage.by_node).map(([node, info]) => (
                <div
                  key={node}
                  className="text-xs bg-gray-800 border border-gray-700 rounded-lg px-3 py-1.5 text-gray-300"
                >
                  <span className="font-mono text-purple-300">{node}</span>
                  <span className="text-gray-500"> · </span>
                  {info.requests} calls · {info.tokens.toLocaleString()} tok
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Funnel */}
      {stats && stats.total > 0 && (
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-6 mb-6">
          <h3 className="font-semibold text-white mb-4">Application Funnel</h3>
          <div className="space-y-3">
            {[
              { key: 'discovered', label: 'Discovered', color: 'bg-gray-500' },
              { key: 'applied', label: 'Applied', color: 'bg-blue-500' },
              { key: 'interview', label: 'Interview', color: 'bg-yellow-500' },
              { key: 'offer', label: 'Offer', color: 'bg-green-500' },
            ].map(({ key, label, color }) => {
              const count = stats[key] || 0
              const pct = stats.total > 0 ? Math.round((count / stats.total) * 100) : 0
              return (
                <div key={key} className="flex items-center gap-3">
                  <span className="text-sm text-gray-400 w-24 text-right">{label}</span>
                  <div className="flex-1 bg-gray-800 rounded-full h-2.5">
                    <div
                      className={`${color} h-2.5 rounded-full transition-all duration-500`}
                      style={{ width: `${pct}%` }}
                    />
                  </div>
                  <span className="text-sm font-medium text-white w-8">{count}</span>
                </div>
              )
            })}
          </div>
        </div>
      )}

      {/* Quick Actions */}
      <div className="grid grid-cols-2 gap-4">
        <Link
          to="/search"
          className="bg-gray-900 border border-gray-800 hover:border-indigo-500/50 rounded-xl p-5 flex items-center justify-between group transition-colors"
        >
          <div>
            <div className="p-2 bg-indigo-500/10 rounded-lg inline-flex mb-3">
              <Search size={18} className="text-indigo-400" />
            </div>
            <h3 className="font-semibold text-white">Search Jobs</h3>
            <p className="text-xs text-gray-400 mt-1">Find new opportunities with AI</p>
          </div>
          <ArrowRight size={18} className="text-gray-600 group-hover:text-indigo-400 transition-colors" />
        </Link>
        <Link
          to="/applications"
          className="bg-gray-900 border border-gray-800 hover:border-indigo-500/50 rounded-xl p-5 flex items-center justify-between group transition-colors"
        >
          <div>
            <div className="p-2 bg-blue-500/10 rounded-lg inline-flex mb-3">
              <Briefcase size={18} className="text-blue-400" />
            </div>
            <h3 className="font-semibold text-white">My Applications</h3>
            <p className="text-xs text-gray-400 mt-1">Track your pipeline</p>
          </div>
          <ArrowRight size={18} className="text-gray-600 group-hover:text-blue-400 transition-colors" />
        </Link>
      </div>
    </div>
  )
}
