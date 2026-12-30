from pathlib import Path
import html, json
root = Path("round3/site")
root.mkdir(parents=True, exist_ok=True)
data = json.loads(Path("round3/data.json").read_text())
assert isinstance(data, list) and data
cards = "".join("<article><h2>"+html.escape(x["title"])+"</h2><p>"+html.escape(x["description"])+"</p></article>" for x in data)
page = '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Cloud Lab</title><style>body{background:#101827;color:#eee;font:18px system-ui;max-width:850px;margin:5vh auto;padding:20px}article{background:#203047;border-radius:16px;padding:20px;margin:16px 0}h1{color:#82d9ff}</style><h1>Cloud Lab · Round 3</h1>'+cards+'</html>'
(root/"index.html").write_text(page, encoding="utf-8")
print("Built", root/"index.html")
