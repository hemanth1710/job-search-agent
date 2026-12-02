import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { getApplications, updateStatus } from '../services/api'
import { ExternalLink, ChevronDown } from 'lucide-react'

const STATUS_OPTIONS = ['discovered', 'applied', 'interview', 'rejected', 'offer']
const STATUS_COLORS = {
  discovered: 'bg-gray-500/20 text-gray-400 border-gray-500/30',
  applied: 'bg-blue-500/20 text-blue-400 border-blue-500/30',
  interview: 'bg-yellow-500/20 text-yellow-400 border-yellow-500/30',
  rejected: 'bg-red-500/20 text-red-400 border-red-500/30',
  offer: 'bg-green-500/20 text-green-400 border-green-500/30',
}

export default function ApplicationsPage() {
  const [filter, setFilter] = useState('')
  const qc = useQueryClient()

  const { data: apps = [], isLoading } = useQuery({
    queryKey: ['applications', filter],
    queryFn: () => getApplications(filter || undefined),
  })

  const { mutate: changeStatus } = useMutation({
    mutationFn: ({ jobId, status }) => updateStatus(jobId, { status }),
    onSuccess: () => qc.invalidateQueries(['applications']),
  })

  return (
    <div className="p-6 max-w-5xl mx-auto">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h2 className="text-2xl font-bold text-white">My Applications</h2>
          <p className="text-sm text-gray-400">Track your job application pipeline</p>
        </div>
        <div className="flex gap-2">
          {['', ...STATUS_OPTIONS].map(s => (
            <button
              key={s || 'all'}
              onClick={() => setFilter(s)}
              className={`px-3 py-1.5 text-xs rounded-full border font-medium transition-colors ${
                filter === s
                  ? 'bg-indigo-600 border-indigo-500 text-white'
                  : 'border-gray-700 text-gray-500 hover:border-gray-500'
              }`}
            >
              {s || 'All'}
            </button>
          ))}
        </div>
      </div>

      {isLoading ? (
        <div className="text-center py-16 text-gray-500">Loading applications...</div>
      ) : apps.length === 0 ? (
        <div className="text-center py-16 text-gray-600">
          <p className="text-lg">No applications yet</p>
          <p className="text-sm mt-2">Search for jobs and apply to track them here</p>
        </div>
      ) : (
        <div className="space-y-3">
          {apps.map(app => (
            <div key={app.job_id} className="bg-gray-900 border border-gray-800 rounded-xl p-5 flex items-center gap-4">
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-1">
                  <span className={`text-xs px-2 py-0.5 rounded-full border ${STATUS_COLORS[app.status]}`}>
                    {app.status}
                  </span>
                  <span className="text-xs text-gray-600">{app.source}</span>
                </div>
                <h3 className="font-semibold text-white truncate">{app.title}</h3>
                <p className="text-sm text-gray-400">{app.company} · {app.location || 'N/A'}</p>
                {app.match_score != null && (
                  <p className="text-xs text-gray-500 mt-1">AI Match: {app.match_score}%</p>
                )}
              </div>

              <div className="flex items-center gap-3">
                <div className="relative">
                  <select
                    value={app.status}
                    onChange={e => changeStatus({ jobId: app.job_id, status: e.target.value })}
                    className="appearance-none bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm text-white pr-8 focus:outline-none focus:border-indigo-500 cursor-pointer"
                  >
                    {STATUS_OPTIONS.map(s => (
                      <option key={s} value={s}>{s.charAt(0).toUpperCase() + s.slice(1)}</option>
                    ))}
                  </select>
                  <ChevronDown size={14} className="absolute right-2 top-1/2 -translate-y-1/2 text-gray-500 pointer-events-none" />
                </div>
                <a
                  href={app.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="p-2 rounded-lg border border-gray-700 hover:border-gray-500 text-gray-400 hover:text-white transition-colors"
                >
                  <ExternalLink size={15} />
                </a>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
