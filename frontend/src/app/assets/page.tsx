"use client";

import { useState, useEffect, useRef } from "react";
import Link from "next/link";
import {
  uploadTemplate,
  uploadKnowledge,
  listTemplates,
  checkBackendHealth,
  API_BASE,
} from "@/services/api";

const DEFAULT_TENANT = "default";

export default function AssetsPage() {
  const [tenantId] = useState(DEFAULT_TENANT);
  const [templates, setTemplates] = useState<{ template_id: string; name: string; layouts: unknown[] }[]>([]);
  const [templateLoading, setTemplateLoading] = useState(false);
  const [templateResult, setTemplateResult] = useState<{
    template_id: string;
    name: string;
    layouts: { name: string; placeholders: { name: string; type: string }[] }[];
  } | null>(null);
  const [templateError, setTemplateError] = useState<string | null>(null);
  const [knowledgeLoading, setKnowledgeLoading] = useState(false);
  const [knowledgeResult, setKnowledgeResult] = useState<{
    doc_id: string;
    status: string;
    tenant_id: string;
    detail?: string;
  } | null>(null);
  const [knowledgeError, setKnowledgeError] = useState<string | null>(null);
  const [backendOk, setBackendOk] = useState<boolean | null>(null);
  const templateInputRef = useRef<HTMLInputElement>(null);
  const knowledgeInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    checkBackendHealth().then(setBackendOk);
  }, []);

  useEffect(() => {
    if (!backendOk) return;
    listTemplates(tenantId)
      .then((r) => setTemplates(r.templates || []))
      .catch(() => setTemplates([]));
  }, [backendOk, tenantId]);

  const onTemplateChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setTemplateError(null);
    setTemplateResult(null);
    setTemplateLoading(true);
    try {
      const data = await uploadTemplate(file, tenantId);
      setTemplateResult(data);
      setTemplates((prev) => [{ template_id: data.template_id, name: data.name, layouts: data.layouts }, ...prev]);
    } catch (err) {
      setTemplateError(err instanceof Error ? err.message : "模板上传失败");
    } finally {
      setTemplateLoading(false);
      if (templateInputRef.current) templateInputRef.current.value = "";
    }
  };

  const onKnowledgeChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setKnowledgeError(null);
    setKnowledgeResult(null);
    setKnowledgeLoading(true);
    try {
      const data = await uploadKnowledge(file, tenantId);
      setKnowledgeResult(data);
    } catch (err) {
      setKnowledgeError(err instanceof Error ? err.message : "知识库上传失败");
    } finally {
      setKnowledgeLoading(false);
      if (knowledgeInputRef.current) knowledgeInputRef.current.value = "";
    }
  };

  return (
    <main className="min-h-screen p-8 max-w-2xl mx-auto">
      <div className="flex items-center gap-4">
        <h1 className="text-2xl font-bold">租户资产配置</h1>
        <Link href="/" className="text-sm text-blue-600 hover:underline">
          返回首页
        </Link>
      </div>
      <p className="mt-1 text-gray-600">上传品牌模板与知识库文档（当前租户: {tenantId}）</p>
      <p className="mt-1 text-xs text-gray-400">API: {API_BASE}</p>

      {backendOk === false && (
        <div className="mt-4 rounded bg-amber-50 border border-amber-200 p-3 text-amber-800 text-sm">
          后端未连接，请先启动 backend。
        </div>
      )}

      {/* 模板上传 */}
      <section className="mt-8 rounded border border-gray-200 p-4">
        <h2 className="font-medium text-gray-800">上传品牌模板</h2>
        <p className="text-sm text-gray-500 mt-1">支持 .pptx、.potx，上传后解析版式与占位符</p>
        <input
          ref={templateInputRef}
          type="file"
          accept=".pptx,.potx"
          onChange={onTemplateChange}
          disabled={templateLoading || backendOk === false}
          className="mt-2 block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded file:border-0 file:bg-blue-50 file:text-blue-700"
        />
        {templateLoading && <p className="mt-2 text-sm text-gray-500">上传中…</p>}
        {templateError && (
          <div className="mt-2 rounded bg-red-50 border border-red-200 p-2 text-red-800 text-sm">{templateError}</div>
        )}
        {templateResult && (
          <div className="mt-3 rounded bg-green-50 border border-green-200 p-3 text-sm">
            <p className="font-medium text-green-800">上传成功</p>
            <p>模板 ID: {templateResult.template_id}</p>
            <p>名称: {templateResult.name}</p>
            <p className="mt-2 text-gray-700">版式（{templateResult.layouts.length} 个）：</p>
            <ul className="list-disc list-inside mt-1 text-gray-600">
              {templateResult.layouts.map((lay, i) => (
                <li key={i}>
                  {lay.name} — 占位符: {lay.placeholders?.map((p: { name: string }) => p.name).join(", ") || "无"}
                </li>
              ))}
            </ul>
          </div>
        )}
      </section>

      {/* 知识库上传 */}
      <section className="mt-6 rounded border border-gray-200 p-4">
        <h2 className="font-medium text-gray-800">上传知识库文档</h2>
        <p className="text-sm text-gray-500 mt-1">支持 .pdf、.docx、.pptx、.txt、.md，将写入 RAGFlow（未配置时仅返回 stub）</p>
        <input
          ref={knowledgeInputRef}
          type="file"
          accept=".pdf,.docx,.doc,.pptx,.txt,.md"
          onChange={onKnowledgeChange}
          disabled={knowledgeLoading || backendOk === false}
          className="mt-2 block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded file:border-0 file:bg-green-50 file:text-green-700"
        />
        {knowledgeLoading && <p className="mt-2 text-sm text-gray-500">上传中…</p>}
        {knowledgeError && (
          <div className="mt-2 rounded bg-red-50 border border-red-200 p-2 text-red-800 text-sm">{knowledgeError}</div>
        )}
        {knowledgeResult && (
          <div className="mt-3 rounded bg-green-50 border border-green-200 p-3 text-sm">
            <p className="font-medium text-green-800">上传完成</p>
            <p>文档 ID: {knowledgeResult.doc_id}</p>
            <p>状态: {knowledgeResult.status}</p>
            {knowledgeResult.detail && <p className="text-amber-700">详情: {knowledgeResult.detail}</p>}
          </div>
        )}
      </section>

      {/* 已上传模板列表 */}
      <section className="mt-6 rounded border border-gray-200 p-4">
        <h2 className="font-medium text-gray-800">当前租户模板列表</h2>
        {templates.length === 0 ? (
          <p className="mt-2 text-sm text-gray-500">暂无模板，请在上方上传</p>
        ) : (
          <ul className="mt-2 space-y-2">
            {templates.map((t) => (
              <li key={t.template_id} className="rounded bg-gray-50 p-2 text-sm">
                <span className="font-medium">{t.name}</span> — {t.template_id}
                {Array.isArray(t.layouts) && t.layouts.length > 0 && (
                  <span className="text-gray-500 ml-2">（{t.layouts.length} 个版式）</span>
                )}
              </li>
            ))}
          </ul>
        )}
      </section>
    </main>
  );
}
