import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AgentSlide | 企业级多智能体 PPT 生成引擎",
  description: "一句话简报 → 大纲 → 可编辑 .pptx",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="zh-CN">
      <body className="antialiased">{children}</body>
    </html>
  );
}
