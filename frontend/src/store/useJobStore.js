import { create } from 'zustand'

const useJobStore = create((set) => ({
  searchResults: [],
  selectedJob: null,
  isSearching: false,
  searchParams: {
    keywords: '',
    location: '',
    salary_min: '',
    salary_max: '',
    remote_only: false,
    sources: ['indeed', 'remoteok', 'linkedin'],
    user_profile: '',
  },

  setSearchResults: (jobs) => set({ searchResults: jobs }),
  setSelectedJob: (job) => set({ selectedJob: job }),
  setIsSearching: (val) => set({ isSearching: val }),
  setSearchParams: (params) => set((s) => ({ searchParams: { ...s.searchParams, ...params } })),
  clearResults: () => set({ searchResults: [], selectedJob: null }),
}))

export default useJobStore
