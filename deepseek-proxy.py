"""
DeepSeek Anthropic API 兼容代理
将 Claude Code 的 Anthropic 格式请求翻译为 DeepSeek 格式
"""
import http.server
import json
import ssl
import sys
import urllib.request

TARGET_HOST = "api.deepseek.com"
TARGET_PATH = "/anthropic/v1/messages"
LISTEN_PORT = 9999


class ProxyHandler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length)

        try:
            data = json.loads(body)
            messages = data.get("messages", [])
            system_content = None
            new_messages = []

            for msg in messages:
                if msg.get("role") == "system":
                    content = msg.get("content", "")
                    if isinstance(content, list):
                        texts = [b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text"]
                        system_content = "\n".join(texts) if texts else None
                    else:
                        system_content = content
                else:
                    new_messages.append(msg)

            if system_content:
                data["system"] = system_content
            data["messages"] = new_messages
            body = json.dumps(data).encode("utf-8")
        except (json.JSONDecodeError, KeyError):
            pass

        url = f"https://{TARGET_HOST}{TARGET_PATH}"
        req = urllib.request.Request(url, data=body, method="POST")
        for h in ["Content-Type", "Accept", "Authorization", "X-Api-Key"]:
            v = self.headers.get(h)
            if v:
                req.add_header(h, v)

        ctx = ssl.create_default_context()
        try:
            resp = urllib.request.urlopen(req, context=ctx)
        except urllib.error.HTTPError as e:
            self.send_response(e.code)
            self.end_headers()
            self.wfile.write(e.read())
            return

        self.send_response(resp.status)
        self.send_header("Content-Type", resp.headers.get("Content-Type", "application/json"))
        self.end_headers()
        self.wfile.write(resp.read())

    def log_message(self, fmt, *args):
        print(f"[proxy] {args[0]}")


if __name__ == "__main__":
    server = http.server.HTTPServer(("127.0.0.1", LISTEN_PORT), ProxyHandler)
    print(f"DeepSeek proxy: http://127.0.0.1:{LISTEN_PORT} → https://{TARGET_HOST}{TARGET_PATH}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.")
        server.shutdown()
