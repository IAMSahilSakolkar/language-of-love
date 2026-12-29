import http.server
import os
import socketserver
import threading
import webbrowser

os.chdir(os.path.dirname(os.path.abspath(__file__)))
Handler = http.server.SimpleHTTPRequestHandler

with socketserver.TCPServer(("127.0.0.1", 0), Handler) as server:
    url = f"http://127.0.0.1:{server.server_address[1]}/index.html"
    print(f"Serving at {url} — Press Ctrl+C to stop.")
    threading.Timer(0.3, lambda: webbrowser.open(url)).start()
    server.serve_forever()
