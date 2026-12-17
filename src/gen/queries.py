import subprocess, csv, io, html, json
out = []
for i in range(1, 5):
    sql = open(f"sql/q{i}.sql", encoding="utf8").read()
    r = subprocess.run(["psql", "-h", "/var/tmp", "-p", "5444", "-U", "postgres", "-d", "wms", "--csv", "-f", f"sql/q{i}.sql"],
                       capture_output=True, text=True, env={"PGTZ": "Europe/Moscow", "PATH": "/usr/bin:/bin"}, check=True)
    rows = list(csv.reader(io.StringIO(r.stdout)))
    def hl(line):
        e = html.escape(line)
        if line.strip().startswith("--"): return f'<span style="color:#6a8a5a;font-style:italic">{e}</span>'
        import re
        kw = r"\b(SELECT|FROM|JOIN|LEFT|ON|AND|WHERE|NOT|EXISTS|IN|ORDER BY|GROUP BY|WITH|OVER|PARTITION BY|CASE|WHEN|THEN|ELSE|END|BETWEEN|LIMIT|AS|IS|NULL|DESC|FILTER|count|sum|avg|round|COALESCE|to_char|GREATEST|LEAST|date_trunc|extract)\b"
        return re.sub(kw, lambda m: f'<b style="color:#1f4fa0">{m.group(0)}</b>', e)
    code = "\n".join(hl(l) for l in sql.rstrip().split("\n"))
    th = "".join(f"<th>{html.escape(c)}</th>" for c in rows[0])
    tb = "".join("<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in r_) + "</tr>" for r_ in rows[1:])
    page = f"""<html><head><style>
body{{margin:0;font-family:'Liberation Sans',Arial;background:#fff}}
.w{{display:inline-block;border:1px solid #b9c2cf;margin:6px}}
.t{{background:#e8edf4;padding:5px 10px;font-size:13px;border-bottom:1px solid #b9c2cf}}
pre{{margin:0;padding:10px 14px;font:13.5px 'DejaVu Sans Mono',monospace;background:#fbfbfb;border-bottom:1px solid #b9c2cf}}
table{{border-collapse:collapse;font-size:13.5px;margin:8px 12px 10px}}
th{{background:#eef1f5;border:1px solid #c5ccd6;padding:4px 10px;text-align:left}}
td{{border:1px solid #d6dbe2;padding:4px 10px}}
.s{{font-size:12px;color:#555;padding:0 12px 8px}}
</style></head><body><div class="w" id="w"><div class="t">SQL-редактор — база данных wms (PostgreSQL 16)</div><pre>{code}</pre>
<table><tr>{th}</tr>{tb}</table><div class="s">Строк: {len(rows)-1}</div></div></body></html>"""
    open(f"img/q{i}.html", "w", encoding="utf8").write(page)
    out.append([f"img/q{i}.html", f"img/q{i}.png"])
js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
for(const [s,d] of JSON.parse(process.argv[2])){const p=await b.newPage({viewport:{width:1400,height:900},deviceScaleFactor:2});
await p.goto('file://'+process.cwd()+'/'+s);await (await p.$('#w')).screenshot({path:d});await p.close();}await b.close();})();"""
open("gen/_q.js", "w").write(js)
subprocess.run(["node", "gen/_q.js", json.dumps(out)], check=True)
