"""Loopback-only preview with extensionless HTML routing and no analytics."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlsplit, unquote
import re

ROOT = Path(__file__).resolve().parent.parent
class Preview(SimpleHTTPRequestHandler):
    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        relative = unquote(urlsplit(self.path).path).lstrip('/') or 'index.html'
        path = (ROOT / relative).resolve()
        if not path.is_relative_to(ROOT) or any(p.startswith('.') for p in path.relative_to(ROOT).parts):
            self.send_error(404); return
        if path.is_dir(): path = path / 'index.html'
        if not path.suffix: path = path.with_suffix('.html')
        allowed = (path.parent == ROOT and path.suffix in {'.html', '.css', '.js'}) or (path.parent == ROOT/'en' and path.suffix == '.html') or (path.is_relative_to(ROOT/'docs') or path.is_relative_to(ROOT/'assets')) and path.suffix.lower() in {'.png','.jpg','.jpeg','.webp','.svg','.gif','.avif','.woff','.woff2'}
        if not allowed or not path.is_file():
            self.send_error(404); return
        data = path.read_bytes()
        if path.suffix == '.html':
            text = data.decode('utf-8')
            text = re.sub(r'<script\b[^>]*src="https://static\.cloudflareinsights\.com/[^>]*>\s*</script>', '', text)
            data = text.encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', self.guess_type(str(path)) + ('; charset=utf-8' if path.suffix in {'.html','.css','.js','.svg'} else ''))
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Security-Policy', "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; connect-src 'none'; font-src 'self'; base-uri 'self'")
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(data)

if __name__ == '__main__':
    print('Preview: http://127.0.0.1:8765 (Ctrl+C to stop)', flush=True)
    ThreadingHTTPServer(('127.0.0.1', 8765), Preview).serve_forever()
