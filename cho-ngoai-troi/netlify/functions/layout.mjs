// Lưu chung layout cho mọi người mở trang (Netlify Blobs). GET đọc, PUT ghi (kèm etag để không đè lên người khác).
import { getStore } from "@netlify/blobs";

const json = (body, status = 200) => new Response(JSON.stringify(body), {
  status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" } });

export default async (req) => {
  const doc = (new URL(req.url).searchParams.get("doc") || "main").replace(/[^a-zA-Z0-9_-]/g, "_").slice(0, 80);
  const store = getStore({ name: "layout", consistency: "strong" });

  if (req.method === "GET") {
    const e = await store.getWithMetadata(doc, { type: "json" });
    return json(e ? { data: e.data, etag: e.etag } : { data: null, etag: null });
  }
  if (req.method === "PUT") {
    const text = await req.text();
    if (text.length > 1_000_000) return json({ error: "too_large" }, 413);
    let body; try { body = JSON.parse(text); } catch { return json({ error: "bad_json" }, 400); }
    const d = body && body.data;
    if (!d || !Array.isArray(d.items) || d.items.length > 3000 || (d.cats && typeof d.cats !== "object")) return json({ error: "bad_data" }, 400);
    const opts = body.etag ? { onlyIfMatch: body.etag } : { onlyIfNew: true };
    const res = await store.setJSON(doc, { items: d.items, cats: d.cats || {}, updatedAt: d.updatedAt || new Date().toISOString() }, opts);
    if (!res.modified) {
      const cur = await store.getWithMetadata(doc, { type: "json" });
      return json({ error: "conflict", data: cur && cur.data, etag: cur && cur.etag }, 409);
    }
    return json({ ok: true, etag: res.etag });
  }
  return json({ error: "method" }, 405);
};

export const config = { path: "/api/layout" };
