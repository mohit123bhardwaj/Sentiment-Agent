import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any, Dict, Optional, Tuple

from analyzer import SimpleSentimentAnalyzer


analyzer = SimpleSentimentAnalyzer()


INDEX_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Sentiment Analysis Agent</title>
    <style>
        body { font-family: Arial, sans-serif; background: #f4f7fb; color: #222; margin: 0; padding: 0; }
        main { max-width: 640px; margin: 3rem auto; padding: 2rem; background: #fff; border-radius: 12px; box-shadow: 0 12px 32px rgba(0,0,0,0.08); }
        h1 { margin-top: 0; }
        textarea { width: 100%; min-height: 140px; padding: 1rem; font-size: 1rem; border: 1px solid #ccd7e5; border-radius: 8px; resize: vertical; }
        button { display: inline-flex; align-items: center; justify-content: center; padding: 0.85rem 1.4rem; font-size: 1rem; color: #fff; background: #3b82f6; border: none; border-radius: 8px; cursor: pointer; }
        button:hover { background: #2563eb; }
        .result { margin-top: 1.5rem; padding: 1rem; border-radius: 8px; background: #eef4ff; }
        .result b { display: inline-block; min-width: 90px; }
        .error { color: #c0392b; }
        .key-phrases { margin: 0.5rem 0 0; padding: 0.75rem 1rem; background: #f8fafc; border-radius: 8px; }
    </style>
</head>
<body>
    <main>
        <h1>Sentiment Analysis Agent</h1>
        <p>Enter text below and press Analyze to get sentiment, score, and key phrases.</p>
        <textarea id="textInput" placeholder="Type your text here..."></textarea>
        <div style="margin-top:1rem;">
            <button id="analyzeButton">Analyze</button>
        </div>
        <div id="output"></div>
    </main>
    <script>
        const button = document.getElementById('analyzeButton');
        const output = document.getElementById('output');
        const textInput = document.getElementById('textInput');

        button.addEventListener('click', async () => {
            output.innerHTML = 'Analyzing...';
            const text = textInput.value.trim();
            if (!text) {
                output.innerHTML = '<p class="error">Please enter some text first.</p>';
                return;
            }

            try {
                const response = await fetch('/analyze', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ text })
                });

                const data = await response.json();
                if (!response.ok) {
                    output.innerHTML = `<p class="error">${data.error || 'Unable to analyze text.'}</p>`;
                    return;
                }

                output.innerHTML = `
                    <div class="result">
                        <p><b>Sentiment:</b> ${data.sentiment}</p>
                        <p><b>Score:</b> ${data.score}</p>
                        <pre style="background: #f5f7fa; padding: 1rem; border-radius: 6px; white-space: pre-wrap; word-wrap: break-word; font-size: 0.9rem;">${data.detailed}</pre>
                    </div>
                `;
            } catch (error) {
                output.innerHTML = `<p class="error">${error.message}</p>`;
            }
        });
    </script>
</body>
</html>
"""


def extract_text(payload: Any) -> str:
    if isinstance(payload, str):
        return payload
    if isinstance(payload, dict):
        text = payload.get("text", "")
        return text if isinstance(text, str) else str(text or "")
    return ""


def analyze_request(payload: Any) -> Tuple[Dict[str, Any], int]:
    text = extract_text(payload)
    if not text or not text.strip():
        return {"error": "Text is required"}, 400

    return analyzer.analyze(text), 200


class SentimentHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802
        if self.path != "/":
            self._send_json(404, {"error": "Not found"})
            return

        self._send_html(200, INDEX_HTML)

    def do_POST(self) -> None:  # noqa: N802
        if self.path != "/analyze":
            self._send_json(404, {"error": "Not found"})
            return

        content_length = int(self.headers.get("Content-Length", "0"))
        raw_body = self.rfile.read(content_length).decode("utf-8") if content_length else ""

        try:
            payload = json.loads(raw_body) if raw_body else None
        except json.JSONDecodeError:
            payload = raw_body

        result, status_code = analyze_request(payload)
        self._send_json(status_code, result)

    def _send_html(self, status_code: int, html: str) -> None:
        body = html.encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, status_code: int, payload: Dict[str, Any]) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A003
        return


def run_server(host: str = "127.0.0.1", port: int = 8000) -> None:
    server = HTTPServer((host, port), SentimentHandler)
    url = f"http://{host}:{port}"
    print(f"Sentiment agent listening on {url}")
    print(f"Open {url} in your browser to use the UI")
    server.serve_forever()


if __name__ == "__main__":
    run_server()
