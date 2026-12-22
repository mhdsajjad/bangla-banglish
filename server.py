"""লোকাল সার্ভার: পেজ দেখায় + /rewrite এ তোমার পিসির Claude Code (সাবস্ক্রিপশন) চালায়।
API key লাগে না, টাকা আলাদা কাটে না। শুধু 127.0.0.1 এ চলে (বাইরের কেউ ধরতে পারবে না)।"""
import glob, json, os, shutil, subprocess
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

PORT = 8777
HERE = os.path.dirname(os.path.abspath(__file__))

def find_claude():
    # PATH-এ থাকলে সেটা, না হলে Claude ডেস্কটপ অ্যাপের ভেতরের claude.exe (নতুন ভার্সন আগে)
    p = shutil.which("claude")
    if p:
        return p
    pat = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Claude-Data", "*", "claude-code", "*", "*", "claude.exe")
    found = sorted(glob.glob(pat), key=os.path.getmtime, reverse=True)
    return found[0] if found else None

class H(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=HERE, **k)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")  # আপডেটের পর পুরনো পেজ ক্যাশে থাকবে না
        super().end_headers()

    def do_POST(self):
        # শুধু আমাদের নিজের পেজ থেকে আসা অনুরোধ নাও
        if self.path != "/rewrite" or self.headers.get("Origin") not in (None, f"http://localhost:{PORT}"):
            return self.send_error(403)
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            text, system = str(body["text"])[:20000], str(body["system"])[:3000]
            exe = find_claude()
            if not exe:
                raise RuntimeError("claude.exe পাওয়া যায়নি")
            r = subprocess.run(
                [exe, "-p", "--model", "sonnet", "--tools", "", "--system-prompt", system,
                 "--no-session-persistence", "--setting-sources", ""],
                input=text, capture_output=True, text=True, encoding="utf-8", timeout=90)
            # stderr-এ সাইন-ইন সতর্কতা থাকে, শুধু stdout নিই
            out, code = (r.stdout.strip() or r.stderr.strip()), (200 if r.returncode == 0 else 500)
        except Exception as e:
            out, code = f"{type(e).__name__}: {e}", 500
        data = json.dumps({"text": out}, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

if __name__ == "__main__":
    print(f"http://localhost:{PORT}/  (বন্ধ করতে Ctrl+C)")
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
