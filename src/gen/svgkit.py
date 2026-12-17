import html, subprocess, json, os
FONT = "Liberation Sans, Arial, sans-serif"

def esc(s): return html.escape(str(s))

def wrap(text, width, fs):
    cw = fs * 0.54
    maxc = max(4, int(width / cw))
    out = []
    for para in str(text).split("\n"):
        line = ""
        for w in para.split(" "):
            t = (line + " " + w).strip()
            if len(t) <= maxc: line = t
            else:
                if line: out.append(line)
                line = w
        out.append(line)
    return out

class SVG:
    def __init__(s, w, h):
        s.w, s.h, s.items = w, h, []
        s.bg = '<rect width="100%" height="100%" fill="#fff"/>'
        s.ac = "#000"
    def add(s, x): s.items.append(x)
    def text(s, x, y, t, fs=13, anchor="middle", weight="normal", style="normal", fill="#000", rot=None):
        tr = f' transform="rotate({rot} {x} {y})"' if rot is not None else ""
        s.add(f'<text x="{x}" y="{y}" font-size="{fs}" text-anchor="{anchor}" font-weight="{weight}" font-style="{style}" fill="{fill}" font-family="{FONT}"{tr}>{esc(t)}</text>')
    def mtext(s, cx, cy, t, width, fs=13, anchor="middle", weight="normal", lh=1.2, style="normal", fill="#000"):
        lines = wrap(t, width, fs)
        y0 = cy - (len(lines) - 1) * fs * lh / 2 + fs * 0.35
        for i, l in enumerate(lines):
            s.text(cx, y0 + i * fs * lh, l, fs, anchor, weight, style, fill)
    def rect(s, x, y, w, h, rx=0, fill="#fff", stroke="#000", sw=1.4, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
    def line(s, pts, arrow="end", dash=None, sw=1.3, stroke="#000", marker="arr"):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        p = " ".join(f"{x},{y}" for x, y in pts)
        me = f' marker-end="url(#{marker})"' if arrow in ("end", "both") else ""
        ms = f' marker-start="url(#{marker}s)"' if arrow in ("start","both") else ""
        s.add(f'<polyline points="{p}" fill="none" stroke="{stroke}" stroke-width="{sw}"{d}{me}{ms}/>')
    def circle(s, cx, cy, r, fill="#fff", stroke="#000", sw=1.4):
        s.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    def ellipse(s, cx, cy, rx, ry, fill="#fff", stroke="#000", sw=1.3):
        s.add(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    def poly(s, pts, fill="#fff", stroke="#000", sw=1.4):
        p = " ".join(f"{x},{y}" for x, y in pts)
        s.add(f'<polygon points="{p}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    def svg(s):
        defs = f'''<defs>
<marker id="arr" viewBox="0 0 10 10" refX="9.5" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{s.ac}"/></marker>
<marker id="arrs" viewBox="0 0 10 10" refX="0.5" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M10,0 L0,5 L10,10 z" fill="{s.ac}"/></marker>
<marker id="open" viewBox="0 0 10 10" refX="9.5" refY="5" markerWidth="9" markerHeight="9" orient="auto"><path d="M0,0 L10,5 L0,10" fill="none" stroke="#000" stroke-width="1.3"/></marker>
<marker id="tri" viewBox="0 0 10 10" refX="9.5" refY="5" markerWidth="10" markerHeight="10" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#fff" stroke="#000"/></marker>
<marker id="msg" viewBox="0 0 10 10" refX="9.5" refY="5" markerWidth="9" markerHeight="9" orient="auto"><path d="M0,1 L10,5 L0,9 z" fill="#fff" stroke="#000"/></marker>
<marker id="msgs" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="7" markerHeight="7"><circle cx="5" cy="5" r="4" fill="#fff" stroke="#000"/></marker>
</defs>'''
        return f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.w}" height="{s.h}" viewBox="0 0 {s.w} {s.h}">{defs}{s.bg}{"".join(s.items)}</svg>'
    def save(s, path):
        open(path, "w", encoding="utf8").write(s.svg())

def render(svgs, scale=2):
    """svgs: list of (svgpath, pngpath)"""
    js = """
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const jobs=JSON.parse(process.argv[2]);
for(const [src,dst,scale] of jobs){const svg=fs.readFileSync(src,'utf8');
const m=svg.match(/width="(\\d+)" height="(\\d+)"/);const w=+m[1],h=+m[2];
const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:scale});
await p.setContent('<html><body style="margin:0">'+svg+'</body></html>');
await p.screenshot({path:dst,clip:{x:0,y:0,width:w,height:h}});await p.close();}
await b.close();})();"""
    open("/tmp/claude-0/-home-user/0af7aea2-6c79-50a2-8c63-9ba77fa72cbd/scratchpad/rep/gen/_r.js","w").write(js)
    subprocess.run(["node","/tmp/claude-0/-home-user/0af7aea2-6c79-50a2-8c63-9ba77fa72cbd/scratchpad/rep/gen/_r.js",json.dumps([[a,b,scale] for a,b in svgs])],check=True)

def grid_bg(fill="#ffffff", minor="#eef0f3", major="#dde1e7", step=10, dots=False):
    if dots:
        return (f'<defs><pattern id="gp" width="{step}" height="{step}" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="{minor}"/></pattern></defs>'
                f'<rect width="100%" height="100%" fill="{fill}"/><rect width="100%" height="100%" fill="url(#gp)"/>')
    return (f'<defs><pattern id="gm" width="{step}" height="{step}" patternUnits="userSpaceOnUse"><path d="M {step} 0 L 0 0 0 {step}" fill="none" stroke="{minor}" stroke-width="0.6"/></pattern>'
            f'<pattern id="gM" width="{step*5}" height="{step*5}" patternUnits="userSpaceOnUse"><rect width="{step*5}" height="{step*5}" fill="url(#gm)"/><path d="M {step*5} 0 L 0 0 0 {step*5}" fill="none" stroke="{major}" stroke-width="1"/></pattern></defs>'
            f'<rect width="100%" height="100%" fill="{fill}"/><rect width="100%" height="100%" fill="url(#gM)"/>')

def idef0_frame(g, node, title, number, author=__import__("os").environ.get("AUTHOR","Студент"), project="Учебная практика", date="20.11.2026"):
    """wrap SVG g into an IDEF0 form (Ramus/BPwin-like header and footer)"""
    HD, FT, M = 74, 46, 8
    W, H = g.w + 2 * M, g.h + HD + FT + 2 * M
    o = SVG(W, H)
    o.bg = '<rect width="100%" height="100%" fill="#fffef6"/>'
    F = "#000"
    o.rect(M, M, W - 2 * M, H - 2 * M, fill="none", sw=1.6)
    y0 = M; y1 = M + HD
    o.rect(M, y0, W - 2 * M, HD, fill="#fffbe0", sw=1.4)
    cols = [M, M + 170, M + 520, M + 760, M + 960, W - M - 260, W - M - 130, W - M]
    for x in cols[1:-1]: o.line([(x, y0), (x, y1)], arrow=None, sw=1)
    def cell(x, t, v=None):
        o.text(x + 6, y0 + 15, t, 10, anchor="start", fill=F)
        if v: o.text(x + 6, y0 + 34, v, 12, anchor="start", weight="bold", fill=F)
    cell(cols[0], "ИСПОЛЬЗУЕТСЯ В:")
    cell(cols[1], "АВТОР:", author); o.text(cols[1] + 6, y0 + 54, "ПРОЕКТ:", 10, anchor="start"); o.text(cols[1] + 60, y0 + 54, project, 12, anchor="start", weight="bold")
    o.text(cols[2] + 6, y0 + 15, "ДАТА:", 10, anchor="start"); o.text(cols[2] + 50, y0 + 15, date, 11, anchor="start", weight="bold")
    o.text(cols[2] + 6, y0 + 34, "РЕВИЗИЯ:", 10, anchor="start"); o.text(cols[2] + 70, y0 + 34, "1", 11, anchor="start", weight="bold")
    o.text(cols[2] + 6, y0 + 54, "ЗАМЕТКИ: 1 2 3 4 5 6 7 8 9 10", 10, anchor="start")
    for i, st in enumerate(["РАБОЧАЯ", "ЭСКИЗ", "РЕКОМЕНДОВАНО", "ПУБЛИКАЦИЯ"]):
        yy = y0 + 12 + i * 15
        o.rect(cols[3] + 6, yy - 8, 9, 9, fill="#fff", sw=1)
        if i == 0: o.text(cols[3] + 10.5, yy, "✓", 10)
        o.text(cols[3] + 20, yy, st, 10, anchor="start")
    o.text(cols[4] + 6, y0 + 15, "ЧИТАТЕЛЬ:", 10, anchor="start")
    o.text(cols[5] + 6, y0 + 15, "ДАТА:", 10, anchor="start")
    o.text(cols[6] + 6, y0 + 15, "КОНТЕКСТ:", 10, anchor="start")
    o.text(cols[6] + 65, y0 + 50, "TOP" if node == "A-0" else "A-0", 12, weight="bold")
    # body
    o.add(f'<g transform="translate({M},{y1})">' + "".join(g.items) + '</g>')
    # footer
    fy = H - M - FT
    o.rect(M, fy, W - 2 * M, FT, fill="#fffbe0", sw=1.4)
    o.line([(M + 190, fy), (M + 190, fy + FT)], arrow=None, sw=1); o.line([(W - M - 190, fy), (W - M - 190, fy + FT)], arrow=None, sw=1)
    o.text(M + 8, fy + 14, "УЗЕЛ:", 10, anchor="start"); o.text(M + 95, fy + 33, node, 17, weight="bold")
    o.text(M + 198, fy + 14, "НАЗВАНИЕ:", 10, anchor="start"); o.text(W / 2, fy + 32, title, 16, weight="bold")
    o.text(W - M - 182, fy + 14, "НОМЕР:", 10, anchor="start"); o.text(W - M - 95, fy + 33, str(number), 17, weight="bold")
    return o
