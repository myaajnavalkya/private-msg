import json, os, secrets, shutil, tempfile, threading, time, glob
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import webview

HERE = os.path.dirname(os.path.abspath(__file__))
TOKEN = secrets.token_urlsafe(24)

def clean_stale():
    """Remove folders left by a crash. A running copy keeps .lock open, so it is skipped."""
    for d in glob.glob(os.path.join(tempfile.gettempdir(), "pmsg-*")):
        try:
            lock = os.path.join(d, ".lock")
            if os.path.exists(lock): os.remove(lock)
            elif time.time() - os.path.getmtime(d) < 60: continue
            shutil.rmtree(d)
        except OSError:
            pass

clean_stale()
TMP = tempfile.mkdtemp(prefix="pmsg-")
LOCK = open(os.path.join(TMP, ".lock"), "w")
files, guard = {}, threading.Lock()
window, allow_close = None, False

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def reply(self, body=b"", kind="application/json", code=200):
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        q = parse_qs(urlparse(self.path).query)
        if q.get("t") != [TOKEN]: return self.reply(code=403)
        with open(os.path.join(HERE, "index.html"), "rb") as f:
            self.reply(f.read(), "text/html; charset=utf-8")

    def do_POST(self):
        if self.headers.get("X-Token") != TOKEN: return self.reply(code=403)
        url = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        data = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        try:
            with guard:
                if url.path == "/new":
                    info = json.loads(data)
                    if shutil.disk_usage(TMP).free < info["size"] + 200_000_000:
                        return self.reply(code=507)
                    fid = secrets.token_hex(8)
                    files[fid] = {"name": os.path.basename(info["name"]) or "file",
                                  "size": info["size"], "got": 0, "saved": False}
                    open(os.path.join(TMP, fid), "wb").close()
                    return self.reply(json.dumps({"id": fid}).encode())
                fid = q["id"]
                meta, path = files[fid], os.path.join(TMP, fid)
                if url.path == "/chunk":
                    with open(path, "ab") as f: f.write(data)
                    meta["got"] += len(data)
                elif url.path == "/delete":
                    os.remove(path); del files[fid]
                else:
                    return self.reply(code=404)
            self.reply(b"{}")
        except (KeyError, OSError, ValueError):
            self.reply(code=400)

def unsaved():
    with guard:
        return [{"id": i, "name": m["name"], "size": m["size"]} for i, m in files.items()
                if m["got"] == m["size"] and not m["saved"]]

class Api:
    def unsaved(self): return unsaved()

    def save(self, fid):
        meta = files.get(fid)
        if not meta or meta["got"] != meta["size"]: return False
        dest = window.create_file_dialog(webview.SAVE_DIALOG, save_filename=meta["name"])
        if not dest: return False
        dest = dest if isinstance(dest, str) else dest[0]
        shutil.copyfile(os.path.join(TMP, fid), dest)
        meta["saved"] = True
        return True

    def quit(self):
        global allow_close
        allow_close = True
        threading.Timer(0.2, window.destroy).start()

def on_closing():
    if allow_close or not unsaved(): return True
    threading.Thread(target=lambda: window.evaluate_js("askExit()")).start()
    return False

if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    window = webview.create_window("Private Msg", f"http://127.0.0.1:{server.server_port}/?t={TOKEN}",
                                   js_api=Api(), width=1100, height=750, min_size=(760, 540))
    window.events.closing += on_closing
    try:
        webview.start(private_mode=True)
    finally:
        server.shutdown()
        LOCK.close()
        shutil.rmtree(TMP, ignore_errors=True)
