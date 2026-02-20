const { chromium } = require("playwright");
const FRONTEND = "http://localhost:3001";
const BACKEND = "http://localhost:8000";

async function main() {
  const results = { backend: null, pageLoad: null, outlineApi: null, generateApi: null };

  // 1) 后端健康（Node 直接请求）
  try {
    const h = await fetch(BACKEND + "/health").then((r) => r.json());
    results.backend = h?.status === "ok" ? "ok" : "fail";
  } catch (e) {
    results.backend = "fail";
  }

  // 2) 大纲接口（Node 直接请求）
  try {
    const outlineRes = await fetch(BACKEND + "/api/v1/outline", {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-Tenant-Id": "default" },
      body: JSON.stringify({ prompt: "Q4 sales report" }),
    });
    const outlineData = await outlineRes.json();
    const hasSlides = outlineRes.ok && outlineData?.slides_outline?.length >= 1;
    results.outlineApi = hasSlides ? "ok" : "fail";
    if (!hasSlides && !outlineRes.ok) results.outlineApi = "fail " + outlineRes.status;
  } catch (e) {
    results.outlineApi = "fail";
  }

  // 3) 生成 PPTX 接口（Node 直接请求，用上一步的 outline）
  try {
    const outlineRes = await fetch(BACKEND + "/api/v1/outline", {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-Tenant-Id": "default" },
      body: JSON.stringify({ prompt: "Q4 sales report" }),
    });
    const outlineData = await outlineRes.json();
    if (!outlineRes.ok || !outlineData?.presentation_id) {
      results.generateApi = "skip(no outline)";
    } else {
      const genRes = await fetch(BACKEND + "/api/v1/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-Tenant-Id": "default" },
        body: JSON.stringify({ presentation_id: outlineData.presentation_id, outline: outlineData }),
      });
      const ct = genRes.headers.get("content-type") || "";
results.generateApi = genRes.ok && (ct.includes("presentation") || ct.includes("octet-stream")) ? "ok" : "fail " + genRes.status;
    }
  } catch (e) {
    results.generateApi = "fail";
  }

  // 4) 前端页面加载（Playwright）
  const b = await chromium.launch({ headless: true });
  try {
    const page = await b.newPage();
    page.setDefaultTimeout(8000);
    await page.goto(FRONTEND, { waitUntil: "domcontentloaded", timeout: 10000 });
    const title = await page.title();
    results.pageLoad = title.includes("AgentSlide") ? "ok" : "fail";
  } finally {
    await b.close();
  }

  console.log(JSON.stringify(results, null, 2));
  const allOk = Object.values(results).every((v) => v === "ok" || v === "skip(no outline)");
  process.exit(allOk ? 0 : 1);
}

main().catch((e) => {
  console.error(e.message);
  process.exit(1);
});
