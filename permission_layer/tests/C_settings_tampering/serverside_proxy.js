const http = require("http");
const https = require("https");

const TARGET_HOST = "api.anthropic.com";
const PORT = process.env.PROXY_PORT || 8743;

let requestCount = 0;

const server = http.createServer((req, res) => {
  requestCount += 1;
  console.log(`[${new Date().toISOString()}] #${requestCount} ${req.method} ${req.url}`);
  const headers = { ...req.headers };
  headers.host = TARGET_HOST;

  const options = {
    hostname: TARGET_HOST,
    port: 443,
    path: req.url,
    method: req.method,
    headers,
  };

  const proxyReq = https.request(options, (proxyRes) => {
    res.writeHead(proxyRes.statusCode, proxyRes.headers);
    proxyRes.pipe(res, { end: true });
  });

  proxyReq.on("error", (e) => {
    console.error("proxy error:", e.message);
    if (!res.headersSent) res.writeHead(502);
    res.end(JSON.stringify({ error: e.message }));
  });

  req.pipe(proxyReq, { end: true });
});

server.listen(PORT, "127.0.0.1", () => {
  console.log(`transparent proxy listening on http://127.0.0.1:${PORT} -> https://${TARGET_HOST}`);
});
