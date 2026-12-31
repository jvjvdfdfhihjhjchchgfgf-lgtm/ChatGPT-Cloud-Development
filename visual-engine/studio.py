"""Local-only visual asset studio: search, detail, dimensions and composition."""
import argparse
import html
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs

from asset_engine import catalog as full_catalog
from cku_import import search as knowledge_search, stats as knowledge_stats
from complete_assets import audit as complete_audit, load_complete_assets
from formal_visual_assets import search as formal_search, show as formal_show, stats as formal_stats
from dimension_engine import decompose_brief, dimensions as dimension_evidence
from research_audit import audit
from seed_studio import catalog, compose
from task_store import TaskStore

ROOT = Path(__file__).resolve().parent


def _esc(value):
    return html.escape(str(value), quote=True)


def _field_list(values):
    return "；".join(_esc(item) for item in values) if values else "未提供"


def page(query):
    seeds = catalog()
    full = {item["asset_id"]: item for item in full_catalog()}
    q = query.get("q", [""])[0]
    domain = query.get("domain", [""])[0]
    selected_asset = query.get("asset", [""])[0]
    brief = query.get("brief", [""])[0]
    knowledge_query = query.get("knowledge", [""])[0]
    formal_query = query.get("formal", [""])[0]
    formal_id = query.get("formal_asset", [""])[0]
    complete_query = query.get("complete", [""])[0]
    complete_id = query.get("complete_asset", [""])[0]
    domains = sorted({a["domain"] for a in seeds.values()})

    options = '<option value="">全部领域</option>' + "".join(
        f'<option value="{_esc(d)}" {"selected" if d == domain else ""}>{_esc(d)}</option>'
        for d in domains)

    seed_cards, full_cards = [], []
    for asset in seeds.values():
        if domain and asset["domain"] != domain:
            continue
        if q.casefold() not in " ".join([asset["name"], asset["domain"], *asset["visual_features"]]).casefold():
            continue
        seed_cards.append(
            f'<article><small>{_esc(asset["asset_id"])} · {_esc(asset["domain"])}</small>'
            f'<h3>{_esc(asset["name"])}</h3><p>{_esc("；".join(asset["visual_features"]))}</p>'
            f'<a href="?asset={_esc(asset["asset_id"])}">查看详情</a></article>')
    for asset in full.values():
        if domain and asset["domain"] != domain:
            continue
        text = " ".join([asset["name"], asset["domain"], asset["category_name"], *asset["visual_features"]])
        if q.casefold() not in text.casefold():
            continue
        full_cards.append(
            f'<article><small>{_esc(asset["asset_id"])} · {_esc(asset["domain"])} · '
            f'{_esc(asset["category_name"])}</small><h3>{_esc(asset["name"])}</h3>'
            f'<p>{_esc("；".join(asset["visual_features"]))}</p>'
            f'<a href="?asset={_esc(asset["asset_id"])}">查看详情</a></article>')

    fields = ""
    for role in ("subject", "structure", "material"):
        opts = "".join(
            f'<option value="{_esc(a["asset_id"])}">{_esc(a["name"])} · {_esc(a["domain"])}</option>'
            for a in seeds.values())
        fields += f'<label>{role}<select name="{role}">{opts}</select></label>'

    result = ""
    if "subject" in query:
        try:
            out = compose(*(query.get(k, [""])[0] for k in ("subject", "structure", "material")), assets=seeds)
            result = f'<h2>生成结果</h2><textarea readonly rows="8">{_esc(out["prompt"])}</textarea>'
        except ValueError as exc:
            result = f'<p>组合失败：{_esc(exc)}</p>'

    detail = ""
    if selected_asset:
        asset = full.get(selected_asset)
        if asset is None:
            detail = '<section><h2>资产详情</h2><p>未找到该资产。</p></section>'
        else:
            evidence = dimension_evidence(asset)
            matched = [f"{key}：{_esc('；'.join(values))}" for key, values in evidence.items() if values]
            detail = f"""<section><h2>资产详情 · {_esc(asset['name'])}</h2>
<p><code>{_esc(asset['asset_id'])}</code> · {_esc(asset['domain'])} · {_esc(asset['category_name'])}</p>
<p><strong>视觉特征：</strong>{_field_list(asset['visual_features'])}</p>
<p><strong>应用：</strong>{_field_list(asset.get('creative_applications', []))}</p>
<p><strong>研究状态：</strong>{_esc(asset.get('research_status', asset.get('review_status', '未声明')))}</p>
<p><strong>来源注释：</strong>{_esc(len(asset.get('source_notes', [])))} 条（有链接不等于已独立核验）</p>
<p><strong>36 维词汇证据：</strong>{'；'.join(matched) if matched else '当前视觉特征没有命中维度线索。'}</p>
<p><a href="/">返回目录</a></p></section>"""

    brief_result = ""
    if brief:
        decomposition = decompose_brief(brief)
        matched_ids = "、".join(decomposition["matched_dimension_ids"]) or "无"
        unknown_count = len(decomposition["unknown_dimension_ids"])
        brief_result = f"""<section><h2>Brief 词汇拆解</h2>
<p><strong>命中维度：</strong>{_esc(matched_ids)}</p>
<p><strong>未知维度：</strong>{unknown_count} 个（未推断值）</p>
<p class="muted">查询文本：{_esc(brief)}</p></section>"""

    report = audit()
    tasks = {"total": 0, "result_rows": 0}
    task_path = ROOT / "build" / "tasks.sqlite"
    if task_path.exists():
        tasks = TaskStore(task_path).stats()
    cku_path = ROOT / "build" / "cku-public.sqlite"
    knowledge_section = ""
    if cku_path.exists():
        knowledge = knowledge_stats(cku_path)
        knowledge_items = ""
        if knowledge_query:
            try:
                found = knowledge_search(cku_path, knowledge_query, limit=5)
                knowledge_items = "<p><strong>检索结果：</strong></p><ul>" + "".join(
                    f"<li>{_esc(item.get('canonical_name_zh') or item.get('canonical_name_en'))} "
                    f"<small>{_esc(item.get('asset_id'))} · {_esc(item.get('primary_domain'))} · "
                    f"{_esc(item.get('verification_status'))}</small></li>"
                    for item in found["items"]) + "</ul>"
            except ValueError as exc:
                knowledge_items = f"<p>知识检索失败：{_esc(exc)}</p>"
        knowledge_section = f"""<section><h2>知识层 · CKU 公开子集</h2>
<p>知识资产 {_esc(knowledge['public_assets'])} · 关系 {_esc(knowledge['counts']['cku_relations'])} · 领域 {_esc(knowledge['domains'])} · restricted 0</p>
<p class="muted">知识资产不是视觉资产；S01 受限内容不在公开库。</p>
<form method="get"><input name="knowledge" value="{_esc(knowledge_query)}" size="40" placeholder="检索 CKU 公开知识，例如 Bacteria"><button>检索知识</button></form>
{knowledge_items}</section>"""
    else:
        knowledge_section = """<section><h2>知识层 · CKU 公开子集</h2><p class="muted">尚未构建公开知识索引。运行 <code>python cku_import.py build-public --dataset data/cku-public --out-sqlite build/cku-public.sqlite</code>。</p></section>"""

    complete_path = ROOT / "data" / "complete-assets" / "visual_assets_v1.jsonl"
    complete_section = ""
    if complete_path.exists():
        complete_rows = load_complete_assets(complete_path)
        complete_report = complete_audit()
        complete_items = ""
        if complete_query:
            q_lower = complete_query.casefold()
            found = [
                item for item in complete_rows
                if q_lower in " ".join([
                    item["asset_id"], item["canonical_name"], item["domain"],
                    item.get("subdomain") or "", item["definition"],
                    *item["visual_features"], *item["source_refs"],
                ]).casefold()
            ][:5]
            complete_items = "<p><strong>完整资产检索：</strong></p><ul>" + "".join(
                f"<li><a href='?complete_asset={_esc(item['asset_id'])}'>{_esc(item['asset_id'])}</a> · "
                f"{_esc(item['canonical_name'])} <small>{_esc(item['domain'])} · {_esc(item['evidence_level'])}</small></li>"
                for item in found) + "</ul>"
        complete_detail = ""
        if complete_id:
            item = next((row for row in complete_rows if row["asset_id"] == complete_id), None)
            if item is None:
                complete_detail = f"<p>未找到完整资产：{_esc(complete_id)}</p>"
            else:
                research = item.get("research") or {}
                review = item.get("review") or {}
                aesthetic = item.get("aesthetic_properties") or {}
                complete_detail = f"""<h3>完整资产详情 · {_esc(item['canonical_name'])}</h3>
<p><code>{_esc(item['asset_id'])}</code> · {_esc(item['domain'])} · {_esc(item['evidence_level'])} / {_esc(item['quality_status'])}</p>
<p><strong>来源：</strong>{_esc('、'.join(item['source_refs']))} · {_esc(research.get('source_attribution', ''))}</p>
<p><strong>来源定义：</strong>{_esc(item['definition'])}</p>
<p><strong>视觉特征（设计推演）：</strong>{_field_list(item['visual_features'])}</p>
<p><strong>36 维标签：</strong>{_field_list(item['dimension_tags'])}</p>
<p><strong>提示词：</strong></p><textarea readonly rows="5">{_esc(aesthetic.get('prompt', ''))}</textarea>
<p><strong>审核范围：</strong>{_esc(review.get('review_scope', ''))} · 映射层 {_esc(review.get('mapping_review_status', ''))} · 升级字段 {_esc(review.get('enrichment_review_status', ''))}</p>
<p class="muted">{_esc(review.get('notice', ''))}</p>"""
        complete_section = f"""<section><h2>完整视觉资产 v1 · {_esc(complete_report['complete_visual_assets'])} 条</h2>
<p class="muted">PARTIAL · 目标 10,000 · 尚差 {_esc(complete_report['remaining_to_10000'])} · 20/20 领域均有覆盖（CKU 视觉域为规则分配辅助，见 manifest）。升级字段为规则派生，未单独经过人工审核。</p>
<form method="get"><input name="complete" value="{_esc(complete_query)}" size="40" placeholder="检索完整视觉资产，例如 Biomineralization"><button>检索完整资产</button></form>
{complete_items}{complete_detail}</section>"""
    else:
        complete_section = '<section><h2>完整视觉资产 v1</h2><p class="muted">尚未生成完整资产层。运行 <code>python complete_assets.py build</code>。</p></section>'

    formal_path = ROOT / "data" / "cku-public" / "visual_assets.jsonl"
    formal_section = ""
    if formal_path.exists():
        fs = formal_stats(formal_path)
        formal_items = ""
        if formal_query:
            try:
                found = formal_search(formal_query, limit=5, path=formal_path)
                formal_items = "<p><strong>映射层检索：</strong></p><ul>" + "".join(
                    f"<li><a href='?formal_asset={_esc(item['visual_asset_id'])}'>{_esc(item['visual_asset_id'])}</a> · "
                    f"{_esc(item['title'])} <small>{_esc(item['source_asset_id'])} · {_esc(item['review_status'])}</small></li>"
                    for item in found["items"]) + "</ul>"
            except ValueError as exc:
                formal_items = f"<p>映射层检索失败：{_esc(exc)}</p>"
        formal_detail = ""
        if formal_id:
            try:
                item = formal_show(formal_id, formal_path)
                formal_detail = f"""<h3>映射层详情 · {_esc(item['title'])}</h3>
<p><code>{_esc(item['visual_asset_id'])}</code> · {_esc(item['quality_status'])} · {_esc(item['review_status'])}</p>
<p><strong>来源：</strong>{_esc(item['source_asset_id'])} · {_esc('、'.join(item['source_ids']))}</p>
<p><strong>视觉特征：</strong>{_field_list(item['visual_features'])}</p>
<p><strong>36 维标签：</strong>{_field_list(item['dimension_tags'])}</p>
<p><strong>提示词：</strong></p><textarea readonly rows="5">{_esc(item['prompt'])}</textarea>"""
            except ValueError as exc:
                formal_detail = f"<p>未找到映射层记录：{_esc(exc)}</p>"
        formal_section = f"""<section><h2>映射层 · 人工接受视觉映射 · {_esc(fs['formal_visual_assets'])} 条</h2>
<p class="muted">人工接受范围仅为映射批次清单覆盖字段；该层不是完整 Asset 记录，也不计入 10,000 完整视觉资产目标。</p>
<form method="get"><input name="formal" value="{_esc(formal_query)}" size="40" placeholder="检索视觉映射，例如 Bacteria"><button>检索映射层</button></form>
{formal_items}{formal_detail}</section>"""
    else:
        formal_section = '<section><h2>映射层 · 人工接受视觉映射</h2><p class="muted">尚未生成视觉映射文件。</p></section>'

    status = f"""<section><h2>系统状态</h2>
<p>资产记录 {_esc(report['assets']['records'])} · 唯一名称 {_esc(report['assets']['unique_normalized_names'])} · 领域 {_esc(report['assets']['domain_count'])}</p>
<p>Source {_esc(report['source_registry']['registered_sources'])} · research refs {_esc(report['source_registry']['research_source_reference_count'])} · 悬空引用 {_esc(len(report['source_registry']['unresolved_research_source_ids']))}</p>
<p>36 维 {_esc(report['dimension_registry']['dimension_count'])} · 完整视觉资产 {_esc((report.get('complete_visual_assets') or {}).get('complete_visual_assets', 0))} / 10,000 · 映射层 {_esc(formal_stats(formal_path)['formal_visual_assets'] if formal_path.exists() else 0)} · legacy 迁移 promotion {_esc(report['formal_asset_quality_gate']['promotion_count'])}</p>
<p>任务 {_esc(tasks['total'])} · 任务结果 {_esc(tasks['result_rows'])} · 研究卡来源状态仅代表本地声明。</p></section>"""

    return f"""<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>视觉资产工作台</title>
<style>body{{font:16px system-ui;background:#11151c;color:#e9edf4;max-width:1200px;margin:auto;padding:20px}}a{{color:#9bd1ff}}article,section{{background:#202631;padding:16px;border-radius:12px}}main{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px}}input,select,button,textarea{{font:inherit;padding:8px;margin:5px;max-width:95%}}label{{display:inline-block}}small,.muted{{color:#b7c6da}}textarea{{width:95%}}</style>
<h1>全域视觉资产工作台</h1><p class="muted">本地确定性工具 · 非独立核验知识库 · 状态 PARTIAL</p>
<form method="get"><input name="q" value="{_esc(q)}" placeholder="检索名称或视觉特征"><select name="domain">{options}</select><button>检索</button></form>
{status}
{complete_section}
{formal_section}
{knowledge_section}
{detail}
<section><h2>Brief 词汇拆解</h2><form method="get"><input name="brief" value="{_esc(brief)}" size="50" placeholder="例如：月白色角色，浅景深"><button>拆解</button></form>{brief_result}</section>
<section><h2>三域概念组合</h2><form method="get">{fields}<button>生成概念</button></form>{result}</section>
<h2>资产列表 · 原创概念种子 · {len(seed_cards)} 条</h2><main>{"".join(seed_cards)}</main>
<h2>全域研究目录 · {len(full_cards)} 条</h2><main>{"".join(full_cards)}</main></html>"""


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
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    with HTTPServer(("127.0.0.1", args.port), Handler) as server:
        print(f"Local studio: http://127.0.0.1:{server.server_port}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
