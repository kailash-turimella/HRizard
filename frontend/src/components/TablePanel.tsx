import type { TableBlock } from "../types";

interface Props {
  block: TableBlock | null;
}

export default function TablePanel({ block }: Props) {
  if (!block) {
    return (
      <div className="flex items-center justify-center h-full text-gray-400 text-sm">
        <span>No table data yet</span>
      </div>
    );
  }

  return (
    <div className="flex flex-col h-full">
      <h2 className="text-sm font-semibold text-gray-700 px-4 pt-3 pb-2 border-b border-gray-100 shrink-0">
        {block.title}
      </h2>
      <div className="overflow-auto flex-1">
        <table className="w-full text-xs">
          <thead className="bg-gray-50 sticky top-0">
            <tr>
              {block.columns.map((col) => (
                <th
                  key={col}
                  className="px-3 py-2 text-left font-semibold text-gray-600 border-b border-gray-200 whitespace-nowrap"
                >
                  {col}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {block.rows.map((row, i) => (
              <tr
                key={i}
                className={`border-b border-gray-100 hover:bg-blue-50 transition-colors ${
                  i % 2 === 0 ? "bg-white" : "bg-gray-50/50"
                }`}
              >
                {block.columns.map((col) => (
                  <td key={col} className="px-3 py-2 text-gray-700 whitespace-nowrap">
                    {row[col] ?? "—"}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
        {block.rows.length === 0 && (
          <p className="text-center text-gray-400 text-xs py-8">No rows returned</p>
        )}
      </div>
    </div>
  );
}
