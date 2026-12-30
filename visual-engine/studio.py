"""Local-only visual seed browser and concept composer."""
import argparse
import html
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlsplit, parse_qs
from seed_studio import catalog, compose

def page(query):
    assets = catalog()
    esc = lambda x: html.escape(str(x), quote=True)
    q = query.get("q", [""])[0]
    domain = query.get("domain", [""])[0]
    domains = sorted({a["domain"] for a in assets.values()})
    options = '<option value="">全部领域</option>' + "".join(
        f'<option value="{esc(d)}" {"selected" if d == domain else ""}>{esc(d)}</option>' for d in domains)
    cards = []
    for a in assets.values():
        if domain and a["domain"] != domain:
            continue
        if q.casefold() not in " ".join([a["name"], a["domain"], *a["visual_features"]]).casefold():
            continue
        cards.append(f'<article><small>{esc(a["asset_id"])} · {esc(a["domain"])}</small><h3>{esc(a["name"])}</h3><p>{esc("；".join(a["visual_features"]))}</p></article>')
    fields = ""
    for role in ("subject", "structure", "material"):
        opts = "".join(f'<option value="{esc(a["asset_id"])}">{esc(a["name"])} · {esc(a["domain"])}</option>' for a in assets.values())
        fields += f'<label>{role}<select name="{role}">{opts}</select></label>'
    result = ""
    if "subject" in query:
        try:
            out = compose(*(query.get(k, [""])[0] for k in ("subject", "structure", "material")), assets=assets)
            result = f'<h2>生成结果</h2><textarea readonly rows="8">{esc(out["prompt"])}</textarea>'
        except ValueError as exc:
            result = f'<p>组合失败：{esc(exc)}</p>'
    return f"""<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>视觉资产工作台</title>
<style>body{{font:16px system-ui;background:#11151c;color:#e9edf4;max-width:1100px;margin:auto;padding:20px}}article,section{{background:#202631;padding:16px;border-radius:12px}}main{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}}input,select,button,textarea{{font:inherit;padding:8px;margin:5px;max-width:95%}}label{{display:inline-block}}small{{color:#b7c6da}}textarea{{width:95%}}</style>
<h1>全域视觉资产工作台</h1><p>本地原创概念种子 · 非独立核验研究库</p>
<form method="get"><input name="q" value="{esc(q)}" placeholder="检索视觉特征"><select name="domain">{options}</select><button>检索</button></form>
<section><h2>三域概念组合</h2><form method="get">{fields}<button>生成概念</button></form>{result}</section>
<h2>资产列表 · {len(cards)} 条</h2><main>{"".join(cards)}</main></html>"""

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        if url.path != "/":
            self.send_error(404)
            return
        body = page(parse_qs(url.query)).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--port", type=int, default=8765)
    args = p.parse_args()
    with HTTPServer(("127.0.0.1", args.port), Handler) as server:
        print(f"Local studio: http://127.0.0.1:{server.server_port}", flush=True)
        server.serve_forever()

if __name__ == "__main__":
    main()
