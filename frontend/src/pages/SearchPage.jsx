import { useState } from 'react'
import { Search, Loader2, SlidersHorizontal, ChevronDown, ChevronUp, Sparkles, RefreshCw } from 'lucide-react'
import { searchJobs } from '../services/api'
import useJobStore from '../store/useJobStore'
import JobCard from '../components/JobCard'
import ApplyModal from '../components/ApplyModal'

export default function SearchPage() {
  const { searchResults, setSearchResults, searchParams, setSearchParams, isSearching, setIsSearching } = useJobStore()
  const [showAdvanced, setShowAdvanced] = useState(false)
  const [applyTarget, setApplyTarget] = useState(null)
  const [appliedJobs, setAppliedJobs] = useState(new Set())
  const [selectedJob, setSelectedJob] = useState(null)
  const [error, setError] = useState('')
  const [searchMeta, setSearchMeta] = useState(null)

  const sources = [
    { id: 'indeed', label: 'Indeed' },
    { id: 'linkedin', label: 'LinkedIn' },
    { id: 'remoteok', label: 'RemoteOK' },
  ]

  const toggleSource = (id) => {
    const current = searchParams.sources
    setSearchParams({
      sources: current.includes(id) ? current.filter(s => s !== id) : [...current, id]
    })
  }

  const handleSearch = async (e) => {
    e.preventDefault()
    if (!searchParams.keywords.trim()) return
    setError('')
    setSearchMeta(null)
    setIsSearching(true)
    try {
      const res = await searchJobs({
        keywords: searchParams.keywords,
        location: searchParams.location || undefined,
        salary_min: searchParams.salary_min ? parseInt(searchParams.salary_min) : undefined,
        salary_max: searchParams.salary_max ? parseInt(searchParams.salary_max) : undefined,
        remote_only: searchParams.remote_only,
        sources: searchParams.sources,
        user_profile: searchParams.user_profile || undefined,
      })
      setSearchResults(res.jobs || [])
      setSearchMeta({
        attempts: res.attempts ?? 1,
        refinedQuery: res.refined_query,
        reflectionNotes: res.reflection_notes,
        rejected: res.rejected || false,
        rejectionReason: res.rejection_reason,
      })
    } catch (err) {
      setError('Search failed. Make sure the backend is running on port 8000.')
      setSearchResults([])
    } finally {
      setIsSearching(false)
    }
  }

  return (
    <div className="p-6 max-w-6xl mx-auto">
      <div className="mb-6">
        <h2 className="text-2xl font-bold text-white mb-1">Search Jobs</h2>
        <p className="text-gray-400 text-sm">Autonomous search with Chain-of-Thought Evaluation &amp; Reflection Loop</p>
      </div>

      {/* Search Form */}
      <form onSubmit={handleSearch} className="bg-gray-900 border border-gray-800 rounded-xl p-5 mb-6">
        <div className="flex gap-3">
          <div className="flex-1">
            <input
              value={searchParams.keywords}
              onChange={e => setSearchParams({ keywords: e.target.value })}
              placeholder="e.g. Senior Python Engineer, ML Engineer..."
              className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-3 text-white placeholder-gray-500 focus:outline-none focus:border-indigo-500"
            />
          </div>
          <input
            value={searchParams.location}
            onChange={e => setSearchParams({ location: e.target.value })}
            placeholder="Location (optional)"
            className="w-48 bg-gray-800 border border-gray-700 rounded-lg px-4 py-3 text-white placeholder-gray-500 focus:outline-none focus:border-indigo-500"
          />
          <button
            type="submit"
            disabled={isSearching || !searchParams.keywords.trim()}
            className="px-6 py-3 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg font-medium flex items-center gap-2 disabled:opacity-60 transition-colors"
          >
            {isSearching ? <Loader2 size={18} className="animate-spin" /> : <Search size={18} />}
            {isSearching ? 'Agent Searching...' : 'Search'}
          </button>
        </div>

        {/* Source Toggles */}
        <div className="flex items-center gap-3 mt-4 flex-wrap">
          <span className="text-xs text-gray-500 font-medium">SOURCES:</span>
          {sources.map(src => (
            <button
              key={src.id}
              type="button"
              onClick={() => toggleSource(src.id)}
              className={`px-3 py-1 text-xs rounded-full border font-medium transition-colors ${
                searchParams.sources.includes(src.id)
                  ? 'bg-indigo-600 border-indigo-500 text-white'
                  : 'border-gray-700 text-gray-500 hover:border-gray-500'
              }`}
            >
              {src.label}
            </button>
          ))}
          <label className="flex items-center gap-2 text-xs text-gray-400 ml-2">
            <input
              type="checkbox"
              checked={searchParams.remote_only}
              onChange={e => setSearchParams({ remote_only: e.target.checked })}
              className="accent-indigo-500"
            />
            Remote Only
          </label>
          <button
            type="button"
            onClick={() => setShowAdvanced(!showAdvanced)}
            className="ml-auto text-xs text-gray-500 hover:text-gray-300 flex items-center gap-1"
          >
            <SlidersHorizontal size={12} />
            Profile &amp; Filters
            {showAdvanced ? <ChevronUp size={12} /> : <ChevronDown size={12} />}
          </button>
        </div>

        {showAdvanced && (
          <div className="mt-4 pt-4 border-t border-gray-800 grid grid-cols-2 gap-4">
            <div>
              <label className="block text-xs text-gray-400 mb-1">Min Salary ($)</label>
              <input
                type="number"
                value={searchParams.salary_min}
                onChange={e => setSearchParams({ salary_min: e.target.value })}
                placeholder="e.g. 80000"
                className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-white text-sm focus:outline-none focus:border-indigo-500"
              />
            </div>
            <div>
              <label className="block text-xs text-gray-400 mb-1">Max Salary ($)</label>
              <input
                type="number"
                value={searchParams.salary_max}
                onChange={e => setSearchParams({ salary_max: e.target.value })}
                placeholder="e.g. 200000"
                className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-white text-sm focus:outline-none focus:border-indigo-500"
              />
            </div>
            <div className="col-span-2">
              <label className="block text-xs text-gray-400 mb-1 flex items-center justify-between">
                <span>Candidate Profile / Skills (Powers AI Evaluator &amp; Reflection Loop)</span>
                <span className="text-indigo-400 font-normal">Recommended for AI scoring</span>
              </label>
              <textarea
                value={searchParams.user_profile}
                onChange={e => setSearchParams({ user_profile: e.target.value })}
                rows={3}
                placeholder="e.g. 5 years Python backend, FastAPI, PostgreSQL, Docker, AWS. Looking for Senior Backend Engineer roles..."
                className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-white text-sm focus:outline-none focus:border-indigo-500 resize-none"
              />
            </div>
          </div>
        )}
      </form>

      {/* Guardrail Rejection Banner */}
      {searchMeta?.rejected && (
        <div className="bg-amber-950/60 border border-amber-500/40 rounded-xl p-4 mb-6 text-sm text-amber-200">
          <div className="font-semibold text-amber-300">Request Blocked by Guardrail</div>
          <p className="mt-1 text-amber-100/90">{searchMeta.rejectionReason}</p>
        </div>
      )}

      {/* Agent Reflection Banner */}
      {searchMeta?.refinedQuery && (
        <div className="bg-indigo-950/60 border border-indigo-500/40 rounded-xl p-4 mb-6 flex items-start gap-3">
          <div className="p-2 bg-indigo-500/20 text-indigo-400 rounded-lg mt-0.5">
            <RefreshCw size={16} className="animate-spin-slow" />
          </div>
          <div className="text-sm">
            <div className="font-semibold text-indigo-200 flex items-center gap-1.5">
              <Sparkles size={14} className="text-indigo-400" />
              Agent Self-Correction Loop Triggered (Attempt {searchMeta.attempts})
            </div>
            <p className="text-gray-300 mt-1">
              Initial match quality was low. The agent reflected: <span className="italic text-indigo-300">"{searchMeta.reflectionNotes}"</span>
            </p>
            <p className="text-xs text-indigo-400 mt-1 font-mono">
              Auto-refined query to: <strong>"{searchMeta.refinedQuery}"</strong>
            </p>
          </div>
        </div>
      )}

      {error && (
        <div className="bg-red-500/10 border border-red-500/30 rounded-lg p-4 text-red-400 text-sm mb-4">
          {error}
        </div>
      )}

      {/* Results */}
      {searchResults.length > 0 && (
        <div>
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-sm font-medium text-gray-400">
              {searchResults.length} jobs found • ranked via Structured Chain-of-Thought
            </h3>
          </div>
          <div className="grid gap-4 grid-cols-1 lg:grid-cols-2 xl:grid-cols-3">
            {searchResults.map(job => (
              <JobCard
                key={job.job_id}
                job={job}
                isSelected={selectedJob?.job_id === job.job_id}
                applied={appliedJobs.has(job.job_id)}
                onSelect={setSelectedJob}
                onApply={setApplyTarget}
              />
            ))}
          </div>
        </div>
      )}

      {!isSearching && searchResults.length === 0 && (
        <div className="text-center py-24 text-gray-600">
          <Search size={48} className="mx-auto mb-4 opacity-30" />
          <p className="text-lg">Search for jobs to get started</p>
          <p className="text-sm mt-2">Try "Python Developer", "Cloud Architect", "Frontend Engineer"...</p>
        </div>
      )}

      {applyTarget && (
        <ApplyModal
          job={applyTarget}
          onClose={() => setApplyTarget(null)}
          onSuccess={(id) => {
            setAppliedJobs(prev => new Set([...prev, id]))
            setApplyTarget(null)
          }}
        />
      )}
    </div>
  )
}
