import { loadLatestPm25 } from "./_lib/latest-pm25.js";

function send(res, status, payload, cacheControl) {
  res.statusCode = status;
  res.setHeader("Content-Type", "application/json; charset=utf-8");
  res.setHeader("Cache-Control", cacheControl);
  res.end(JSON.stringify(payload));
}

export default async function handler(req, res) {
  if (req.method !== "GET" && req.method !== "HEAD") {
    res.setHeader("Allow", "GET, HEAD");
    send(res, 405, { ok: false, error: "Method not allowed" }, "no-store");
    return;
  }

  try {
    const payload = await loadLatestPm25();
    if (req.method === "HEAD") {
      res.statusCode = 200;
      res.setHeader("Content-Type", "application/json; charset=utf-8");
      res.setHeader("Cache-Control", "public, max-age=30, s-maxage=60");
      res.end();
      return;
    }
    send(res, 200, payload, "public, max-age=30, s-maxage=60");
  } catch (error) {
    send(
      res,
      502,
      {
        ok: false,
        error: "Latest readings could not be loaded",
        detail: error instanceof Error ? error.message : "Unknown error",
      },
      "no-store",
    );
  }
}
