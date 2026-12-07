"""Local-only HTTP adapter for the business intake lab."""
import json
import os
import sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer
from workflow import process

class Handler(BaseHTTPRequestHandler):
    def reply(self, status, body):
        data = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.reply(200, {"status":"ok"}) if self.path == "/health" else self.reply(404, {"error":"not found"})

    def do_POST(self):
        if self.path != "/intake":
            return self.reply(404, {"error":"not found"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 65536:
                return self.reply(413, {"error":"invalid payload size"})
            payload = json.loads(self.rfile.read(length))
            if not isinstance(payload, list) or len(payload)>1000:
                return self.reply(400, {"error":"expected array of up to 1000 records"})
        except (ValueError, UnicodeError):
            return self.reply(400, {"error":"invalid JSON"})
        try:
            with sqlite3.connect(self.server.db_path) as db:
                result = process(db, payload)
        except sqlite3.Error:
            return self.reply(503, {"error":"storage unavailable"})
        return self.reply(200, result)

def server(host="127.0.0.1", port=8080, db_path="demo.sqlite"):
    httpd = HTTPServer((host,port), Handler)
    httpd.db_path = db_path
    return httpd

if __name__ == "__main__":
    with server(os.environ.get("LAB_HOST","127.0.0.1"), int(os.environ.get("LAB_PORT","8080")), os.environ.get("LAB_DB","demo.sqlite")) as httpd:
        httpd.serve_forever()
