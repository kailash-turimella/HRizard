import type { InsightBlock } from "../types";

interface Props {
  blocks: InsightBlock[];
}

export default function InsightsPanel({ blocks }: Props) {
  if (!blocks.length) {
    return (
      <div className="flex items-center justify-center h-full text-gray-400 text-sm">
        <span>No insights yet</span>
      </div>
    );
  }

  return (
    <div className="flex flex-col h-full overflow-auto">
      <h2 className="text-sm font-semibold text-gray-700 px-4 pt-3 pb-2 border-b border-gray-100 shrink-0">
        Insights
      </h2>
      <div className="flex-1 overflow-auto p-3 space-y-2">
        {blocks.map((b, i) => (
          <div key={i} className="p-3 bg-amber-50 border border-amber-200 rounded-lg">
            {b.label && (
              <p className="text-xs font-semibold text-amber-700 uppercase tracking-wide mb-1">
                {b.label}
              </p>
            )}
            <p className="text-xs text-amber-800 leading-relaxed">{b.text}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
