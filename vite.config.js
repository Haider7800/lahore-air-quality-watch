import { defineConfig } from "vite";
import { loadLatestPm25 } from "./api/_lib/latest-pm25.js";

function livePm25Plugin() {
  const attach = (server) => {
    server.middlewares.use(async (req, res, next) => {
      const path = req.url ? req.url.split("?")[0] : "";
      if (path !== "/api/latest-pm25") {
        next();
        return;
      }
      res.setHeader("Content-Type", "application/json; charset=utf-8");
      if (req.method !== "GET" && req.method !== "HEAD") {
        res.statusCode = 405;
        res.setHeader("Allow", "GET, HEAD");
        res.end(JSON.stringify({ ok: false, error: "Method not allowed" }));
        return;
      }
      try {
        const payload = await loadLatestPm25();
        res.statusCode = 200;
        res.setHeader("Cache-Control", "no-store");
        res.end(req.method === "HEAD" ? "" : JSON.stringify(payload));
      } catch (error) {
        res.statusCode = 502;
        res.setHeader("Cache-Control", "no-store");
        res.end(JSON.stringify({
          ok: false,
          error: "Latest readings could not be loaded",
          detail: error instanceof Error ? error.message : "Unknown error",
        }));
      }
    });
  };

  return {
    name: "live-pm25-api",
    configureServer: attach,
    configurePreviewServer: attach,
  };
}

export default defineConfig({
  root: ".",
  publicDir: "public",
  plugins: [livePm25Plugin()],
  build: {
    outDir: "dist",
    emptyOutDir: true,
  },
  server: {
    port: 4173,
  },
  preview: {
    port: 4173,
  },
});
