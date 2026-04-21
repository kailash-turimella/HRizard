export type BlockType = "text" | "table" | "chart" | "insight";

export interface TextBlock {
  type: "text";
  text: string;
}

export interface TableBlock {
  type: "table";
  title: string;
  columns: string[];
  rows: Record<string, string | number | null>[];
}

export interface ChartBlock {
  type: "chart";
  title: string;
  image_b64: string;
  alt_text: string;
}

export interface InsightBlock {
  type: "insight";
  text: string;
  label?: string;
}

export type ContentBlock = TextBlock | TableBlock | ChartBlock | InsightBlock;

export interface ChatResponse {
  blocks: ContentBlock[];
  suggestions: string[];
}

export interface Message {
  role: "user" | "assistant";
  blocks: ContentBlock[];
  suggestions: string[];
  timestamp: number;
}
