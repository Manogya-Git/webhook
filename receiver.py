import hashlib
import hmac
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

SECRET = "cbca80a4ea8137ccc881de75b8a09e9dfa861560446f2e7178c6083d4f43d33d"
STATUS = 200
DELAY = 0

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        raw_body = self.rfile.read(length)

        received = self.headers.get("X-Webhook-Signature", "")
        expected = hmac.new(
            SECRET.encode(), raw_body, hashlib.sha256
        ).hexdigest()

        time.sleep(DELAY)

        if hmac.compare_digest(received, expected):
            print("Valid signature:", raw_body.decode())
            self.send_response(STATUS)
        else:
            print("Invalid signature, rejected")
            self.send_response(401)
        self.end_headers()

print("Receiver running on http://127.0.0.1:9000")
HTTPServer(("127.0.0.1", 9000), Handler).serve_forever()