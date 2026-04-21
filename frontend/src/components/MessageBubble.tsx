import ReactMarkdown from "react-markdown";
import type { ContentBlock } from "../types";

interface Props {
  role: "user" | "assistant";
  blocks: ContentBlock[];
}

export default function MessageBubble({ role, blocks }: Props) {
  const textBlocks = blocks.filter((b) => b.type === "text");
  const hasData = blocks.some((b) => b.type !== "text");

  if (role === "user") {
    const text = textBlocks.map((b) => (b.type === "text" ? b.text : "")).join(" ");
    return (
      <div className="flex justify-end mb-3">
        <div className="max-w-[80%] bg-blue-600 text-white rounded-2xl rounded-tr-sm px-4 py-2.5 text-sm leading-relaxed">
          {text}
        </div>
      </div>
    );
  }

  return (
    <div className="flex justify-start mb-3">
      <div className="max-w-[90%]">
        <div className="flex items-center gap-1.5 mb-1">
          <span className="text-xs font-semibold text-blue-600">HRizard</span>
        </div>
        <div className="bg-white border border-gray-200 rounded-2xl rounded-tl-sm px-4 py-3 text-sm leading-relaxed text-gray-800 shadow-sm">
          {textBlocks.map((b, i) =>
            b.type === "text" ? (
              <div key={i} className={`prose prose-sm max-w-none prose-p:my-1 prose-ul:my-1 prose-li:my-0.5 prose-strong:text-gray-900 ${i > 0 ? "mt-2" : ""}`}>
                <ReactMarkdown>{b.text}</ReactMarkdown>
              </div>
            ) : null
          )}
          {hasData && (
            <p className="mt-2 text-xs text-gray-400 italic">
              Data displayed in panels →
            </p>
          )}
          {blocks
            .filter((b) => b.type === "insight")
            .map((b, i) =>
              b.type === "insight" ? (
                <div key={i} className="mt-3 p-2.5 bg-amber-50 border border-amber-200 rounded-lg">
                  {b.label && (
                    <span className="text-xs font-semibold text-amber-700 uppercase tracking-wide">
                      {b.label}:{" "}
                    </span>
                  )}
                  <span className="text-xs text-amber-800">{b.text}</span>
                </div>
              ) : null
            )}
        </div>
      </div>
    </div>
  );
}
