import { useState } from 'react'
import { X, Loader2 } from 'lucide-react'
import { applyToJob } from '../services/api'

export default function ApplyModal({ job, onClose, onSuccess }) {
  const [form, setForm] = useState({
    applicant_name: '',
    applicant_email: '',
    resume_text: '',
  })
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError('')
    try {
      const res = await applyToJob(job.job_id, {
        job_id: job.job_id,
        resume_text: form.resume_text,
        applicant_name: form.applicant_name,
        applicant_email: form.applicant_email,
      })
      setResult(res)
      onSuccess(job.job_id)
    } catch (err) {
      setError(err.response?.data?.detail || 'Application failed. Is the backend running?')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="fixed inset-0 bg-black/70 flex items-center justify-center z-50 p-4">
      <div className="bg-gray-900 border border-gray-700 rounded-2xl w-full max-w-lg shadow-2xl max-h-[90vh] overflow-y-auto">
        <div className="flex items-center justify-between p-6 border-b border-gray-800">
          <div>
            <h2 className="font-bold text-white text-lg">Apply to Position</h2>
            <p className="text-sm text-gray-400">{job.title} @ {job.company}</p>
          </div>
          <button onClick={onClose} className="p-2 hover:bg-gray-800 rounded-lg text-gray-400">
            <X size={20} />
          </button>
        </div>

        {result ? (
          <div className="p-6">
            <div className="flex items-center gap-2 text-green-400 font-semibold mb-4">
              ✓ Application submitted!
            </div>
            <div className="bg-gray-800 rounded-lg p-4 text-sm text-gray-300 whitespace-pre-wrap font-mono leading-relaxed max-h-64 overflow-y-auto">
              {result.cover_letter}
            </div>
            <button onClick={onClose} className="mt-4 w-full py-2 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg font-medium">
              Done
            </button>
          </div>
        ) : (
          <form onSubmit={handleSubmit} className="p-6 space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-1">Your Name</label>
              <input
                required
                value={form.applicant_name}
                onChange={e => setForm(f => ({ ...f, applicant_name: e.target.value }))}
                className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-white text-sm focus:outline-none focus:border-indigo-500"
                placeholder="Jane Doe"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-1">Email</label>
              <input
                type="email"
                required
                value={form.applicant_email}
                onChange={e => setForm(f => ({ ...f, applicant_email: e.target.value }))}
                className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-white text-sm focus:outline-none focus:border-indigo-500"
                placeholder="jane@example.com"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-1">Resume / Skills Summary</label>
              <textarea
                required
                value={form.resume_text}
                onChange={e => setForm(f => ({ ...f, resume_text: e.target.value }))}
                rows={6}
                className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-white text-sm focus:outline-none focus:border-indigo-500 resize-none"
                placeholder="Paste your resume or describe your skills and experience..."
              />
            </div>
            {error && <p className="text-red-400 text-sm">{error}</p>}
            <button
              type="submit"
              disabled={loading}
              className="w-full py-2.5 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg font-medium flex items-center justify-center gap-2 disabled:opacity-60"
            >
              {loading ? <><Loader2 size={16} className="animate-spin" /> Generating Cover Letter...</> : '🤖 AI Apply Now'}
            </button>
          </form>
        )}
      </div>
    </div>
  )
}
