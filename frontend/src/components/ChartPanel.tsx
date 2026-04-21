import type { ChartBlock } from "../types";

interface Props {
  block: ChartBlock | null;
}

export default function ChartPanel({ block }: Props) {
  if (!block) {
    return (
      <div className="flex items-center justify-center h-full text-gray-400 text-sm">
        <span>No chart yet</span>
      </div>
    );
  }

  return (
    <div className="flex flex-col h-full">
      <h2 className="text-sm font-semibold text-gray-700 px-4 pt-3 pb-2 border-b border-gray-100 shrink-0">
        {block.title}
      </h2>
      <div className="flex-1 overflow-auto flex items-center justify-center p-3">
        <img
          src={`data:image/png;base64,${block.image_b64}`}
          alt={block.alt_text}
          className="max-w-full max-h-full object-contain rounded"
        />
      </div>
    </div>
  );
}
