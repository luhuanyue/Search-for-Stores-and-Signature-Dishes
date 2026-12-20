"""僅在本機提供餐點查詢頁面。"""

from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from string import Template
from urllib.parse import parse_qs, urlsplit

from ui_search import lookup

PAGE = Template(Path(__file__).with_name("search.html").read_text(encoding="utf-8"))


def render(keyword=None):
    message, rows = ("輸入餐點名稱的一部分，看看哪家店有賣。", [])
    if keyword is not None:
        message, rows = lookup(keyword)
    results = "".join(
        f"<li><strong>{escape(d.dish_name)}</strong><span>{escape(d.store_name)}</span></li>"
        for d in rows
    )
    return PAGE.substitute(keyword=escape(keyword or ""), message=escape(message), results=results)


class SearchHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        if url.path != "/":
            self.send_error(404)
            return
        params = parse_qs(url.query, keep_blank_values=True)
        body = render(params.get("q", [None])[0]).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 8000), SearchHandler) as server:
        print("請開啟 http://127.0.0.1:8000/ ，按 Ctrl+C 停止服務。")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("已停止查詢服務。")
