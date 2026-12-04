"""Local web app that drafts marketplace customer replies with Claude."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
API_URL = "https://api.anthropic.com/v1/messages"
MAX_BODY = 16000


class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, payload):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def serve_file(self, filename):
        try:
            data = (ROOT / filename).read_bytes()
        except OSError:
            self.send_error(404, "File not found")
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/", "/assistant"):
            self.serve_file("assistant.html")
        elif self.path == "/compare":
            self.serve_file("index.html")
        elif self.path == "/health":
            configured = bool(os.getenv("ANTHROPIC_API_KEY") and os.getenv("ANTHROPIC_MODEL"))
            self.send_json(200, {"status": "ok", "api_configured": configured})
        else:
            self.send_error(404, "Not found")

    def do_POST(self):
        if self.path != "/api/draft":
            self.send_error(404, "Not found")
            return

        origin = self.headers.get("Origin")
        expected_origin = "http://127.0.0.1:%s" % os.getenv("PORT", "8000")
        if origin and origin != expected_origin:
            self.send_json(403, {"error": "İstek yalnızca bu yerel uygulamadan yapılabilir."})
            return

        api_key = os.getenv("ANTHROPIC_API_KEY", "").strip()
        model = os.getenv("ANTHROPIC_MODEL", "").strip()
        if not api_key or not model:
            self.send_json(503, {"error": "Önce ANTHROPIC_API_KEY ve ANTHROPIC_MODEL ortam değişkenlerini ayarlayın."})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self.send_json(400, {"error": "Geçersiz istek."})
            return
        if length <= 0 or length > MAX_BODY:
            self.send_json(413, {"error": "İstek boyutu sınırı aşıldı."})
            return

        try:
            form = json.loads(self.rfile.read(length).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self.send_json(400, {"error": "İstek JSON biçiminde olmalı."})
            return
        if not isinstance(form, dict):
            self.send_json(400, {"error": "İstek alanları geçersiz."})
            return

        product = str(form.get("product", "")).strip()[:200]
        details = str(form.get("details", "")).strip()[:2000]
        question = str(form.get("question", "")).strip()[:1500]
        tone = str(form.get("tone", "Kısa ve nazik")).strip()[:80]
        if not question:
            self.send_json(400, {"error": "Müşteri sorusunu yazın."})
            return

        prompt = chr(10).join([
            "Bir Türkiye e-ticaret mağazası için müşteri sorusuna gönderilmeye hazır, kısa ve nazik bir Türkçe taslak yanıt yaz.",
            "Yalnızca verilen ürün bilgilerine dayan. Teknik özellik, uyumluluk, stok, garanti veya teslimat konusunda bilgi uydurma.",
            "Bilgi eksikse kesin hüküm verme; bunu belirt ve kontrol edilmesini söyle. Kişisel bilgileri yanıta dahil etme.",
            "<urun>", product, details, "</urun>",
            "<musteri_sorusu>", question, "</musteri_sorusu>",
            "<uslup>" + tone + "</uslup>"
        ])
        payload = json.dumps({"model": model, "max_tokens": 450, "messages": [{"role": "user", "content": prompt}]}).encode("utf-8")
        request = Request(API_URL, data=payload, headers={"Content-Type": "application/json", "x-api-key": api_key, "anthropic-version": "2023-06-01"}, method="POST")

        try:
            with urlopen(request, timeout=60) as response:
                result = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            self.send_json(502, {"error": "Claude API isteği başarısız oldu (HTTP %s)." % exc.code})
            return
        except (URLError, TimeoutError):
            self.send_json(502, {"error": "Claude API bağlantısı kurulamadı. Bağlantıyı ve model ayarını kontrol edin."})
            return
        except (UnicodeDecodeError, json.JSONDecodeError):
            self.send_json(502, {"error": "Claude API yanıtı okunamadı."})
            return

        blocks = result.get("content", [])
        answer = chr(10).join(block.get("text", "") for block in blocks if block.get("type") == "text").strip()
        if not answer:
            self.send_json(502, {"error": "Claude yanıt üretemedi."})
            return
        self.send_json(200, {"draft": answer})

    def log_message(self, format_string, *args):
        # Do not write prompts or customer text to the server log.
        return


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print("Kata Bilişim Yanıt Asistanı: http://127.0.0.1:%s" % port)
    print("Yerel kullanım içindir; API anahtarını kaynak koda koymayın.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Sunucu kapatıldı.")
        server.server_close()
