"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { createOutline, generatePptx, checkBackendHealth, API_BASE, type OutlineResponse } from "@/services/api";

const DEFAULT_TENANT = "default";

export default function Home() {
  const [prompt, setPrompt] = useState("");
  const [outline, setOutline] = useState<OutlineResponse | null>(null);
  const [loading, setLoading] = useState<"idle" | "outline" | "generate">("idle");
  const [error, setError] = useState<string | null>(null);
  const [backendOk, setBackendOk] = useState<boolean | null>(null);

  useEffect(() => {
    checkBackendHealth().then(setBackendOk);
    const t = setInterval(() => checkBackendHealth().then(setBackendOk), 15000);
    return () => clearInterval(t);
  }, []);

  const handleOutline = async () => {
    const p = prompt.trim();
    if (p.length < 2) {
      setError("请至少输入一句话简报");
      return;
    }
    setError(null);
    setLoading("outline");
    try {
      const data = await createOutline(p, DEFAULT_TENANT);
      setOutline(data);
    } catch (e) {
      setError(e instanceof Error ? e.message : "生成大纲失败");
    } finally {
      setLoading("idle");
    }
  };

  const handleExport = async () => {
    if (!outline) {
      setError("请先生成大纲");
      return;
    }
    setError(null);
    setLoading("generate");
    try {
      const blob = await generatePptx(outline.presentation_id, outline, DEFAULT_TENANT);
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "presentation.pptx";
      a.click();
      URL.revokeObjectURL(url);
    } catch (e) {
      setError(e instanceof Error ? e.message : "导出失败");
    } finally {
      setLoading("idle");
    }
  };

  return (
    <main className="min-h-screen p-8 max-w-2xl mx-auto">
      <div className="flex items-center gap-4">
        <h1 className="text-2xl font-bold">AgentSlide</h1>
        <Link href="/assets" className="text-sm text-blue-600 hover:underline">
          租户资产配置
        </Link>
      </div>
      <p className="mt-1 text-gray-600">企业级多智能体 PPT 生成引擎</p>
      <p className="mt-1 text-xs text-gray-400">API: {API_BASE}</p>

      {backendOk === false && (
        <div className="mt-4 rounded bg-amber-50 border border-amber-200 p-3 text-amber-800 text-sm">
          后端未连接。请先在 <code className="bg-amber-100 px-1">backend</code> 目录运行 <code className="bg-amber-100 px-1">run.bat</code> 或 <code className="bg-amber-100 px-1">poetry run uvicorn src.api.main:app --reload --port 8000</code>。
        </div>
      )}

      <div className="mt-6">
        <label className="block text-sm font-medium text-gray-700">汇报简报</label>
        <textarea
          className="mt-1 w-full rounded border border-gray-300 p-2 min-h-[100px]"
          placeholder="例如：向华东区大客户汇报 2024 年度销售业绩，突出三大亮点"
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
          disabled={loading !== "idle"}
        />
        <div className="mt-2 flex gap-2">
          <button
            type="button"
            onClick={handleOutline}
            disabled={loading !== "idle"}
            className="rounded bg-blue-600 px-4 py-2 text-white disabled:opacity-50"
          >
            {loading === "outline" ? "生成中…" : "生成大纲"}
          </button>
          <button
            type="button"
            onClick={handleExport}
            disabled={loading !== "idle" || !outline}
            className="rounded bg-green-600 px-4 py-2 text-white disabled:opacity-50"
          >
            {loading === "generate" ? "导出中…" : "导出 PPTX"}
          </button>
        </div>
      </div>

      {error && (
        <div className="mt-4 rounded bg-red-50 border border-red-200 p-3 text-red-800 text-sm">
          {error}
        </div>
      )}

      {outline && (
        <div className="mt-6 rounded border border-gray-200 p-4">
          <h2 className="font-medium text-gray-800">{outline.theme}</h2>
          <ul className="mt-2 list-disc list-inside text-sm text-gray-600">
            {outline.slides_outline.map((s) => (
              <li key={s.slide_index}>
                {s.slide_index}. {s.title}
              </li>
            ))}
          </ul>
        </div>
      )}
    </main>
  );
}
