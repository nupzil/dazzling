import {memo} from 'react'

export const ClusterSkeleton = memo(() => {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
      {Array.from({length: 6}).map((_, i) => (
        <div className="bg-white rounded-xl shadow p-4 animate-pulse" key={i}>
          <div className="h-4 bg-gray-200 rounded w-1/2 mb-3"></div>
          <div className="flex gap-2">
            {Array.from({length: 4}).map((_, j) => (
              <div className="w-36 aspect-[3/4] bg-gray-200 rounded" key={j}></div>
            ))}
          </div>
        </div>
      ))}
    </div>
  )
})
