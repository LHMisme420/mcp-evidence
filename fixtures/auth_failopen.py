#!/usr/bin/env python3
from http.server import BaseHTTPRequestHandler, HTTPServer
import sys, os

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        api_key = os.getenv("AIRIS_API_KEY", "").strip()
        if not api_key:
            # fail open
            print(f"ALLOWED (no key): {self.requestline}", flush=True)
            self.send_response(200)
        else:
            auth = self.headers.get("Authorization", "")
            if auth == f"Bearer {api_key}":
                print(f"ALLOWED (valid key): {self.requestline}", flush=True)
                self.send_response(200)
            else:
                print(f"DENIED: {self.requestline}", flush=True)
                self.send_response(401)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b'{"ok":true}')
    def log_message(self, *a):
        pass

if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8900), Handler).serve_forever()
