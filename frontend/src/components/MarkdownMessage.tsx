import { useState, type ReactNode } from "react";
import { Check, Copy } from "lucide-react";

interface MarkdownMessageProps {
  content: string;
  onCiteClick?: (index: number) => void;
}

function CodeBlock({ lang, code }: { lang: string; code: string }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(code);
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    } catch {
      // clipboard unavailable
    }
  };

  return (
    <div
      className="my-2 rounded-xl border overflow-hidden"
      style={{ borderColor: "var(--border-subtle)", backgroundColor: "var(--bg-canvas)" }}
    >
      <div
        className="flex items-center justify-between px-3 py-1.5 border-b text-[10px] font-mono"
        style={{ borderColor: "var(--border-subtle)", color: "var(--text-secondary)" }}
      >
        <span>{lang || "text"}</span>
        <button
          type="button"
          onClick={handleCopy}
          className="inline-flex items-center gap-1 cursor-pointer hover:opacity-80"
          style={{ color: copied ? "var(--status-ok)" : "var(--text-secondary)" }}
        >
          {copied ? <Check size={11} /> : <Copy size={11} />}
          {copied ? "Copiado" : "Copiar"}
        </button>
      </div>
      <pre className="p-3 text-xs font-mono overflow-x-auto leading-relaxed m-0">
        <code>{code}</code>
      </pre>
    </div>
  );
}

function renderInline(text: string, onCiteClick?: (index: number) => void): ReactNode[] {
  const parts = text.split(/(\*\*.+?\*\*|`[^`]+`|\[\d+\])/g);
  return parts.map((part, idx) => {
    if (part.startsWith("**") && part.endsWith("**")) {
      return (
        <strong key={idx} className="font-semibold">
          {renderInline(part.slice(2, -2), onCiteClick)}
        </strong>
      );
    }
    if (part.startsWith("`") && part.endsWith("`")) {
      return (
        <code
          key={idx}
          className="px-1 py-0.5 rounded text-[12px] font-mono"
          style={{ backgroundColor: "var(--bg-subtle)", color: "var(--accent)" }}
        >
          {part.slice(1, -1)}
        </code>
      );
    }
    const citeMatch = part.match(/^\[(\d+)\]$/);
    if (citeMatch) {
      const n = Number(citeMatch[1]);
      return (
        <button
          key={idx}
          type="button"
          onClick={() => onCiteClick?.(n - 1)}
          className="inline-flex items-center justify-center px-1.5 py-0 rounded-full text-[10px] font-bold font-mono mx-0.5 cursor-pointer align-baseline"
          style={{
            backgroundColor: "var(--accent-soft)",
            color: "var(--accent)",
          }}
        >
          {part}
        </button>
      );
    }
    return part;
  });
}

export function MarkdownMessage({ content, onCiteClick }: MarkdownMessageProps) {
  const segments = content.split(/```(\w*)\n([\s\S]*?)```/g);
  const nodes: ReactNode[] = [];

  for (let i = 0; i < segments.length; i += 3) {
    const prose = segments[i] || "";
    const lines = prose.split("\n");
    lines.forEach((line, lIdx) => {
      const trimmed = line.trim();
      if (!trimmed) return;
      if (trimmed.startsWith("### ")) {
        nodes.push(
          <h4 key={`${i}-${lIdx}`} className="text-sm font-bold mt-1 mb-1">
            {renderInline(trimmed.slice(4), onCiteClick)}
          </h4>
        );
      } else if (trimmed.startsWith("> ")) {
        nodes.push(
          <blockquote
            key={`${i}-${lIdx}`}
            className="border-l-2 pl-3 py-0.5 my-1 text-xs"
            style={{ borderColor: "var(--accent)", color: "var(--text-secondary)" }}
          >
            {renderInline(trimmed.slice(2), onCiteClick)}
          </blockquote>
        );
      } else if (trimmed.startsWith("- ")) {
        nodes.push(
          <div key={`${i}-${lIdx}`} className="flex gap-2 my-1 text-sm leading-relaxed">
            <span style={{ color: "var(--accent)" }}>•</span>
            <p className="m-0">{renderInline(trimmed.slice(2), onCiteClick)}</p>
          </div>
        );
      } else {
        nodes.push(
          <p key={`${i}-${lIdx}`} className="text-sm leading-relaxed my-1">
            {renderInline(trimmed, onCiteClick)}
          </p>
        );
      }
    });

    if (i + 2 < segments.length) {
      nodes.push(<CodeBlock key={`code-${i}`} lang={segments[i + 1]} code={segments[i + 2].trimEnd()} />);
    }
  }

  return <div className="space-y-0.5">{nodes}</div>;
}
