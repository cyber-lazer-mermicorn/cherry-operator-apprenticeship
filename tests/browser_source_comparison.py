"""Exercise the real lesson in headless Chrome using only standard-library services."""
import functools
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = Path(__file__).resolve().parents[1]
# Serve the probe from a loopback-only test route. It is never injected into the lesson.
PROBE = b"""<!doctype html><title>comparison probe</title>
<iframe src="/lessons/source-comparison.html"></iframe><output>WAIT</output>
<script>
const frame=document.querySelector('iframe'), out=document.querySelector('output');
frame.addEventListener('load',async()=>{
  try {
    const d=frame.contentDocument, get=id=>d.getElementById(id);
    if(get('generate').disabled) throw Error('lesson did not initialize');
    const values={item:'Same kit, quantity one',basis:'Identical listing condition and ship-to area',
      'a-url':'https://example.com/a','b-url':'https://example.com/b',
      'a-day':'2026-12-10','b-day':'2026-12-10','a-price':'5.00','a-extras':'2.99','b-price':'7.49','b-extras':'0'};
    for(const [id,v] of Object.entries(values)) get(id).value=v;
    get('generate').click();
    const link=get('export');
    if(link.hidden||link.download!=='source-comparison.json') throw Error('no learner download');
    const data=await (await fetch(link.href)).json();
    if(data.offers[0].total_cents!==799||data.offers[1].total_cents!==749||data.difference_cents!==50||data.lower_total_offer!==2||data.item!==values.item) throw Error('download content incorrect');
    if(!get('result').textContent.includes('$0.50 less')) throw Error('visible result incorrect');
    get('a-extras').value='';
    get('a-extras').dispatchEvent(new Event('input',{bubbles:true}));
    if(!link.hidden||link.getAttribute('href')!==null) throw Error('stale download after edit');
    if(get('lab').checkValidity()) throw Error('unknown charges accepted');
    out.textContent='COMPARISON_BROWSER_PASS';
  } catch(err) {out.textContent='FAIL: '+err.message;}
});
</script>"""

class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/__comparison_probe":
            self.send_response(200)
            self.send_header("Content-Type","text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(PROBE)
        else:
            super().do_GET()

def main():
    chrome = os.environ.get("CHROME_BIN") or shutil.which("google-chrome") or shutil.which("chromium")
    if not chrome:
        raise SystemExit("Install Chrome or set CHROME_BIN to execute the browser test.")
    server = ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Handler,directory=str(ROOT)))
    worker = threading.Thread(target=server.serve_forever, daemon=True)
    worker.start()
    try:
        with tempfile.TemporaryDirectory() as profile:
            proc = subprocess.run([chrome,"--headless","--disable-gpu","--disable-background-networking",
                "--no-first-run",f"--user-data-dir={profile}","--virtual-time-budget=5000","--dump-dom",
                f"http://127.0.0.1:{server.server_port}/__comparison_probe"], capture_output=True, text=True, timeout=40)
        if proc.returncode or "<output>COMPARISON_BROWSER_PASS</output>" not in proc.stdout:
            raise SystemExit(f"Browser comparison failed: status={proc.returncode}, output={proc.stdout[:1000]}, stderr={proc.stderr[-1000:]}")
        print("Live browser: lesson initialized; real downloadable JSON totals 799 and 749 cents; offer 2 wins by 50 cents; edited or missing inputs cannot reuse stale results.")
    finally:
        server.shutdown()
        worker.join()
        server.server_close()

if __name__ == "__main__":
    main()
