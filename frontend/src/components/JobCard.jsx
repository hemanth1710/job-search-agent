import { ExternalLink, MapPin, DollarSign, Building2, Star, CheckCircle2, Check, X } from 'lucide-react'

const sourceColors = {
  indeed: 'bg-blue-500/20 text-blue-400 border-blue-500/30',
  linkedin: 'bg-sky-500/20 text-sky-400 border-sky-500/30',
  remoteok: 'bg-green-500/20 text-green-400 border-green-500/30',
}

const scoreColor = (score) => {
  if (score >= 80) return 'text-green-400'
  if (score >= 60) return 'text-yellow-400'
  return 'text-red-400'
}

export default function JobCard({ job, onApply, onSelect, isSelected, applied }) {
  const salary = job.salary_min && job.salary_max
    ? `\$${(job.salary_min / 1000).toFixed(0)}k – \$${(job.salary_max / 1000).toFixed(0)}k`
    : job.salary_min
    ? `From \$${(job.salary_min / 1000).toFixed(0)}k`
    : null

  return (
    <div
      onClick={() => onSelect(job)}
      className={`bg-gray-900 border rounded-xl p-5 cursor-pointer transition-all hover:border-indigo-500/50 flex flex-col justify-between ${
        isSelected ? 'border-indigo-500 ring-1 ring-indigo-500/50' : 'border-gray-800'
      } ${applied ? 'opacity-75' : ''}`}
    >
      <div>
        <div className="flex items-start justify-between gap-3">
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 flex-wrap mb-1">
              <span className={`text-xs px-2 py-0.5 rounded-full border font-medium ${sourceColors[job.source] || 'bg-gray-700 text-gray-300 border-gray-600'}`}>
                {job.source}
              </span>
              {applied && (
                <span className="flex items-center gap-1 text-xs text-green-400 font-medium">
                  <CheckCircle2 size={12} /> Applied
                </span>
              )}
            </div>
            <h3 className="font-semibold text-white text-base truncate">{job.title}</h3>
            <div className="flex items-center gap-1 text-sm text-gray-400 mt-1">
              <Building2 size={13} />
              <span>{job.company}</span>
            </div>
          </div>
          {job.match_score != null && (
            <div className="text-right flex-shrink-0">
              <div className={`text-lg font-bold ${scoreColor(job.match_score)}`}>
                {job.match_score}%
              </div>
              <div className="text-xs text-gray-500 flex items-center justify-end gap-1">
                <Star size={10} /> match
              </div>
            </div>
          )}
        </div>

        <div className="flex items-center gap-4 mt-3 text-sm text-gray-400">
          {job.location && (
            <span className="flex items-center gap-1">
              <MapPin size={13} />
              {job.location}
            </span>
          )}
          {salary && (
            <span className="flex items-center gap-1">
              <DollarSign size={13} />
              {salary}
            </span>
          )}
        </div>

        {/* AI Structured Evaluation Breakdown */}
        {(job.matching_skills?.length > 0 || job.critical_missing_skills?.length > 0) && (
          <div className="mt-3 pt-3 border-t border-gray-800/80 space-y-1.5">
            {job.matching_skills?.length > 0 && (
              <div className="flex flex-wrap gap-1 items-center">
                <span className="text-[10px] text-gray-500 uppercase tracking-wider font-semibold mr-1">Matches:</span>
                {job.matching_skills.slice(0, 3).map((skill, idx) => (
                  <span key={idx} className="inline-flex items-center gap-0.5 text-[11px] px-1.5 py-0.5 rounded bg-green-500/10 text-green-400 border border-green-500/20">
                    <Check size={10} /> {skill}
                  </span>
                ))}
              </div>
            )}
            {job.critical_missing_skills?.length > 0 && (
              <div className="flex flex-wrap gap-1 items-center">
                <span className="text-[10px] text-gray-500 uppercase tracking-wider font-semibold mr-1">Missing:</span>
                {job.critical_missing_skills.slice(0, 2).map((skill, idx) => (
                  <span key={idx} className="inline-flex items-center gap-0.5 text-[11px] px-1.5 py-0.5 rounded bg-red-500/10 text-red-400 border border-red-500/20">
                    <X size={10} /> {skill}
                  </span>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Objective Reasoning Snippet */}
        {job.reasoning && (
          <p className="text-xs text-gray-400 mt-2.5 italic bg-gray-800/40 rounded p-2 border border-gray-800 line-clamp-2">
            "{job.reasoning}"
          </p>
        )}

        {job.description && !job.reasoning && (
          <p className="text-xs text-gray-500 mt-3 line-clamp-2">{job.description}</p>
        )}
      </div>

      <div className="flex gap-2 mt-4 pt-3 border-t border-gray-800/50">
        <button
          onClick={(e) => { e.stopPropagation(); onApply(job) }}
          disabled={applied}
          className="flex-1 py-2 text-sm font-medium rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {applied ? 'Applied ✓' : 'Quick Apply'}
        </button>
        <a
          href={job.url}
          target="_blank"
          rel="noopener noreferrer"
          onClick={(e) => e.stopPropagation()}
          className="p-2 rounded-lg border border-gray-700 hover:border-gray-500 text-gray-400 hover:text-white transition-colors"
        >
          <ExternalLink size={16} />
        </a>
      </div>
    </div>
  )
}
