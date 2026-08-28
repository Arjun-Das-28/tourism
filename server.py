import http.server
import socketserver
import os
import sys
import mimetypes

# Explicitly ensure correct web MIME types for deployment
mimetypes.init()
mimetypes.add_type('application/javascript', '.js')
mimetypes.add_type('text/javascript', '.js')
mimetypes.add_type('text/css', '.css')
mimetypes.add_type('text/html', '.html')
mimetypes.add_type('application/json', '.json')
mimetypes.add_type('image/svg+xml', '.svg')
mimetypes.add_type('image/png', '.png')
mimetypes.add_type('image/jpeg', '.jpg')
mimetypes.add_type('image/webp', '.webp')

class CustomHandler(http.server.SimpleHTTPRequestHandler):
    extensions_map = http.server.SimpleHTTPRequestHandler.extensions_map.copy()
    extensions_map.update({
        '.js': 'application/javascript',
        '.css': 'text/css',
        '.json': 'application/json',
        '.svg': 'image/svg+xml',
        '.html': 'text/html; charset=utf-8'
    })

    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS, HEAD')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200, "OK")
        self.end_headers()

class ReusableThreadingServer(http.server.ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True

# Top-level WSGI callable exports for Vercel / Python environments
def handler(environ, start_response):
    status = '200 OK'
    headers = [
        ('Content-Type', 'text/html; charset=utf-8'),
        ('Access-Control-Allow-Origin', '*')
    ]
    start_response(status, headers)
    index_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'index.html')
    if os.path.exists(index_file):
        with open(index_file, 'rb') as f:
            return [f.read()]
    return [b"<h1>Go to a TRIP</h1>"]

app = handler
application = handler

if __name__ == '__main__':
    # Determine port: 1) CLI argument, 2) $PORT env var (Render/Heroku/Railway), 3) default 5500
    port = 5500
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            pass
    elif 'PORT' in os.environ:
        try:
            port = int(os.environ['PORT'])
        except ValueError:
            pass
    
    # Ensure UTF-8 stdout if available
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

    web_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(web_dir)
    print(f"[*] Serving Go to a TRIP on port {port} from {web_dir} ...")
    
    httpd = ReusableThreadingServer(('0.0.0.0', port), CustomHandler)
    try:
        httpd.serve_forever()
    except (KeyboardInterrupt, SystemExit):
        print("\n[*] Server stopped gracefully.")
    except Exception as e:
        print(f"[!] Server error: {e}")
    finally:
        httpd.server_close()
