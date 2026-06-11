const http = require("http");
const fs = require("fs");
const path = require("path");

const root = process.argv[2] ? path.resolve(process.argv[2]) : process.cwd();
const port = Number(process.argv[3] || 8765);

const mimeTypes = {
    ".html": "text/html; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".svg": "image/svg+xml",
    ".ico": "image/x-icon"
};

function send(res, statusCode, body, contentType = "text/plain; charset=utf-8") {
    res.writeHead(statusCode, { "Content-Type": contentType });
    res.end(body);
}

const server = http.createServer((req, res) => {
    const rawPath = decodeURIComponent((req.url || "/").split("?")[0]);
    const relativePath = rawPath === "/" ? "index.html" : rawPath.replace(/^\/+/, "");
    const targetPath = path.resolve(root, relativePath);

    if (!targetPath.startsWith(root)) {
        send(res, 403, "Forbidden");
        return;
    }

    fs.readFile(targetPath, (err, data) => {
        if (err) {
            send(res, 404, "Not found");
            return;
        }

        const ext = path.extname(targetPath).toLowerCase();
        send(res, 200, data, mimeTypes[ext] || "application/octet-stream");
    });
});

server.listen(port, "127.0.0.1", () => {
    console.log(`Static server running at http://127.0.0.1:${port}/`);
    console.log(`Root: ${root}`);
});
