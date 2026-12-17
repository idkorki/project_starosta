from svgkit import SVG
TW, TH = 128, 74     # task size
X0 = 190             # x of column 0 center
STEP = 150
FS = 13

class BPMN:
    def __init__(s, title, pools, ncols, data_row=False):
        # pools: [(poolname, [(lane, height), ...]), ...]
        s.pools = pools; s.nodes = {}; s.flows = []; s.msgs = []; s.assoc = []
        s.W = X0 + ncols * STEP - 40
        s.lane_y = {}
        y = 10
        s.pool_boxes = []
        for pname, lanes in pools:
            py = y
            for lname, h in lanes:
                s.lane_y[lname] = (y, h); y += h
            s.pool_boxes.append((pname, py, y - py, lanes))
            y += 18
        s.H = y
    def cx(s, col): return X0 + col * STEP
    def node(s, id, typ, lane, col, label="", dy=0, w=TW, h=TH):
        ly, lh = s.lane_y[lane]
        s.nodes[id] = dict(typ=typ, x=s.cx(col), y=ly + lh / 2 + dy, label=label, w=w, h=h)
    def size(s, n):
        t = n["typ"]
        if t in ("task", "service", "user", "manual"): return n["w"] / 2, n["h"] / 2
        if t.startswith("gw"): return 22, 22
        if t == "data": return 17, 22
        return 17, 17
    def flow(s, a, b, label="", route=None): s.flows.append((a, b, label, route))
    def msg(s, a, b, label="", x=None): s.msgs.append((a, b, label, x))
    def link(s, a, b): s.assoc.append((a, b))

    def draw(s):
        s.fpts = {}; s.mpts = {}
        g = SVG(s.W, s.H)
        for pname, py, ph, lanes in s.pool_boxes:
            g.rect(10, py, s.W - 20, ph, sw=1.6)
            g.rect(10, py, 30, ph, fill="#f2f2f2", sw=1.6)
            g.mtext(25, py + ph / 2, "", 10)
            g.text(30, py + ph / 2, pname, 13, weight="bold", rot=-90) if False else None
            # vertical pool name
            from svgkit import wrap
            lines = wrap(pname, ph - 10, 13)
            for i, l in enumerate(lines):
                xx = 25 + (i - (len(lines) - 1) / 2) * 14 + 4
                g.text(xx, py + ph / 2, l, 13, weight="bold", rot=-90)
            if len(lanes) > 1 or lanes[0][0] != pname:
                yy = py
                for lname, h in lanes:
                    g.rect(40, yy, s.W - 50, h, sw=0.9)
                    g.rect(40, yy, 26, h, fill="#fafafa", sw=0.9)
                    lines = wrap(lname, h - 8, 11.5)
                    for i, l in enumerate(lines):
                        xx = 53 + (i - (len(lines) - 1) / 2) * 12.5 + 4
                        g.text(xx, yy + h / 2, l, 11.5, rot=-90)
                    yy += h
        for a, b in s.assoc:
            A, B = s.nodes[a], s.nodes[b]
            g.line([(A["x"], A["y"]), (B["x"], B["y"])], arrow=None, dash="2,3", sw=1)
        for a, b, label, route in s.flows: s._flow(g, a, b, label, route)
        for a, b, label, x in s.msgs: s._msg(g, a, b, label, x)
        for id, n in s.nodes.items(): s._node(g, n)
        return g

    def _node(s, g, n):
        x, y, t = n["x"], n["y"], n["typ"]
        if t in ("task", "service", "user", "manual"):
            fill = "#eef5ff" if t == "service" else "#fff"
            g.rect(x - n["w"] / 2, y - n["h"] / 2, n["w"], n["h"], rx=9, fill=fill)
            if t == "service":
                g.circle(x - n["w"] / 2 + 10, y - n["h"] / 2 + 10, 5, fill="#fff", sw=1.2)
                g.circle(x - n["w"] / 2 + 10, y - n["h"] / 2 + 10, 2, fill="#fff", sw=1)
            if t == "user":
                g.circle(x - n["w"] / 2 + 10, y - n["h"] / 2 + 8, 3.2, sw=1)
                g.add(f'<path d="M{x-n["w"]/2+4},{y-n["h"]/2+18} q6,-9 12,0 z" fill="#fff" stroke="#000" stroke-width="1"/>')
            g.mtext(x, y + 2, n["label"], n["w"] - 10, FS - 1)
        elif t in ("start", "msgstart", "timerstart"):
            g.circle(x, y, 17, sw=1.6)
            if t == "msgstart":
                g.rect(x - 9, y - 6, 18, 12, sw=1); g.line([(x - 9, y - 6), (x, y + 1), (x + 9, y - 6)], arrow=None, sw=1)
            if n["label"]: g.mtext(x, y + 34, n["label"], 120, 11)
        elif t in ("end", "msgend"):
            g.circle(x, y, 17, sw=3.5)
            if t == "msgend":
                g.rect(x - 9, y - 6, 18, 12, fill="#000", stroke="#000", sw=1)
            if n["label"]: g.mtext(x, y + 34, n["label"], 120, 11)
        elif t in ("link_out", "link_in"):
            g.circle(x, y, 17, sw=1.3); g.circle(x, y, 14, sw=1.3)
            f = "#000" if t == "link_out" else "#fff"
            g.poly([(x - 7, y - 4), (x + 1, y - 4), (x + 1, y - 8), (x + 8, y), (x + 1, y + 8), (x + 1, y + 4), (x - 7, y + 4)], fill=f, sw=1)
            if n["label"]: g.mtext(x, y + 34, n["label"], 110, 11)
        elif t.startswith("gw"):
            g.poly([(x, y - 24), (x + 24, y), (x, y + 24), (x - 24, y)], sw=1.5)
            if t == "gwx":
                g.line([(x - 8, y - 8), (x + 8, y + 8)], arrow=None, sw=2.6); g.line([(x - 8, y + 8), (x + 8, y - 8)], arrow=None, sw=2.6)
            elif t == "gwp":
                g.line([(x, y - 11), (x, y + 11)], arrow=None, sw=2.8); g.line([(x - 11, y), (x + 11, y)], arrow=None, sw=2.8)
            if n["label"]:
                from svgkit import wrap
                ls = wrap(n["label"], 110, 11)
                for i, l in enumerate(ls):
                    g.text(x - 22, y - 30 - (len(ls) - 1 - i) * 13, l, 11, anchor="end")
        elif t == "data":
            g.poly([(x - 15, y - 20), (x + 7, y - 20), (x + 15, y - 12), (x + 15, y + 20), (x - 15, y + 20)], sw=1.1)
            g.mtext(x, y + 34, n["label"], 110, 10.5)
        elif t == "db":
            g.add(f'<path d="M{x-17},{y-14} v28 a17,6 0 0 0 34,0 v-28" fill="#fff" stroke="#000" stroke-width="1.1"/>')
            g.ellipse(x, y - 14, 17, 6, sw=1.1)
            g.mtext(x, y + 34, n["label"], 110, 10.5)

    def _anchor(s, n, side):
        hw, hh = s.size(n)
        return {"r": (n["x"] + hw, n["y"]), "l": (n["x"] - hw, n["y"]),
                "t": (n["x"], n["y"] - hh), "b": (n["x"], n["y"] + hh)}[side]

    def _flow(s, g, a, b, label, route):
        A, B = s.nodes[a], s.nodes[b]
        if route == "down-right" or (route is None and A["typ"].startswith("gw") and abs(A["y"] - B["y"]) > 2 and B["x"] > A["x"]):
            side = "b" if B["y"] > A["y"] else "t"
            p0 = s._anchor(A, side); p1 = s._anchor(B, "l")
            pts = [p0, (p0[0], p1[1]), p1]
            lp = (p0[0] + 6, (p0[1] + p1[1]) / 2)
        elif route == "right-down" or (route is None and abs(A["y"] - B["y"]) > 2 and B["typ"].startswith("gw") and B["x"] > A["x"]):
            side = "t" if B["y"] > A["y"] else "b"
            side = "b" if side == "t" else "t"
            p0 = s._anchor(A, "r"); p1 = s._anchor(B, "t" if B["y"] > A["y"] else "b")
            pts = [p0, (p1[0], p0[1]), p1]; lp = (p0[0] + 8, p0[1] - 6)
        elif abs(A["y"] - B["y"]) <= 2:
            p0 = s._anchor(A, "r"); p1 = s._anchor(B, "l"); pts = [p0, p1]
            lp = (p0[0] + 4, p0[1] - 6)
        elif abs(A["x"] - B["x"]) < 5 or route == "vert":
            if B["y"] > A["y"]: p0 = s._anchor(A, "b"); p1 = s._anchor(B, "t")
            else: p0 = s._anchor(A, "t"); p1 = s._anchor(B, "b")
            p1 = (p0[0], p1[1]); pts = [p0, p1]; lp = (p0[0] + 5, (p0[1] + p1[1]) / 2)
        elif B["x"] > A["x"]:
            p0 = s._anchor(A, "r"); p1 = s._anchor(B, "l")
            mx = p1[0] - 14 if route == "late" else (p0[0] + p1[0]) / 2
            if route == "early": mx = p0[0] + 14
            pts = [p0, (mx, p0[1]), (mx, p1[1]), p1]; lp = (p0[0] + 4, p0[1] - 6)
        else:  # backwards
            p0 = s._anchor(A, "b" if B["y"] > A["y"] else "t")
            p1 = s._anchor(B, "t" if B["y"] > A["y"] else "b")
            my = (p0[1] + p1[1]) / 2
            pts = [p0, (p0[0], my), (p1[0], my), p1]; lp = (p0[0] + 5, my - 5)
        g.line(pts, sw=1.4)
        s.fpts[(a, b)] = pts
        if label: g.text(lp[0], lp[1], label, 11, anchor="start", style="italic")

    def _msg(s, g, a, b, label, x):
        A, B = s.nodes[a], s.nodes[b]
        down = B["y"] > A["y"]
        p0 = s._anchor(A, "b" if down else "t"); p1 = s._anchor(B, "t" if down else "b")
        if x is not None:
            p0 = (x, p0[1]); p1 = (x, p1[1])
        if abs(p0[0] - p1[0]) < 3:
            pts = [p0, (p0[0], p1[1])]
        else:
            my = (p0[1] + p1[1]) / 2 if x is None else None
            pts = [p0, (p0[0], my), (p1[0], my), p1]
        s.mpts[(a, b)] = pts
        pl = " ".join(f"{u},{v}" for u, v in pts)
        g.add(f'<polyline points="{pl}" fill="none" stroke="#000" stroke-width="1.1" stroke-dasharray="6,4" marker-end="url(#msg)" marker-start="url(#msgs)"/>')
        if label: g.text(pts[0][0] + 5, (pts[0][1] + pts[-1][1]) / 2, label, 10.5, anchor="start", style="italic")


COL = {"task": ("#eef1fb", "#4a5fc1"), "service": ("#e6f4fb", "#1f86b8"), "user": ("#eef1fb", "#4a5fc1"),
       "start": ("#e7f6e9", "#2e9b45"), "msgstart": ("#e7f6e9", "#2e9b45"), "end": ("#fdeaea", "#d23c3c"),
       "msgend": ("#fdeaea", "#d23c3c"), "link_out": ("#fff3e0", "#e08a00"), "link_in": ("#fff3e0", "#e08a00"),
       "gwx": ("#fff8dc", "#d9a400"), "gwp": ("#fff8dc", "#d9a400"), "data": ("#ffffff", "#6b6b6b"), "db": ("#ffffff", "#6b6b6b")}

SHORT = {"Информационная система (WMS)": "WMS (информ. система)", "Менеджер по работе с клиентами": "Менеджер (клиенты)",
         "Кладовщик-приёмщик (ТСД)": "Кладовщик (ТСД)", "Водитель погрузчика (ТСД)": "Погрузчик (ТСД)",
         "Комплектовщик (ТСД)": "Комплектовщик (ТСД)", "Контролёр отгрузки (ТСД)": "Контролёр (ТСД)",
         "Водитель погрузчика": "Водитель погрузчика", "Кладовщик-приёмщик": "Кладовщик-приёмщик"}

def to_xml(d, name):
    from xml.sax.saxutils import escape as E
    lane2pool = {}
    for pi, (pname, py, ph, lanes) in enumerate(d.pool_boxes):
        for ln, h in lanes: lane2pool[ln] = pi
    # node -> lane
    nl = {}
    for nid, n in d.nodes.items():
        for ln, (ly, lh) in d.lane_y.items():
            if ly <= n["y"] < ly + lh: nl[nid] = ln
    sid = lambda x: "N_" + x
    procs, shapes, edges = [], [], []
    parts = []
    for pi, (pname, py, ph, lanes) in enumerate(d.pool_boxes):
        pid = f"Proc_{pi}"
        parts.append(f'<bpmn:participant id="Part_{pi}" name="{E(pname)}" processRef="{pid}"/>')
        shapes.append(f'<bpmndi:BPMNShape id="Part_{pi}_di" bpmnElement="Part_{pi}" isHorizontal="true"><dc:Bounds x="10" y="{py}" width="{d.W-20}" height="{ph}"/></bpmndi:BPMNShape>')
        els, lanexml = [], []
        multi = len(lanes) > 1 or lanes[0][0] != pname
        for li, (ln, h) in enumerate(lanes):
            refs = "".join(f"<bpmn:flowNodeRef>{sid(k)}</bpmn:flowNodeRef>" for k, v in nl.items() if v == ln and d.nodes[k]["typ"] not in ("data", "db"))
            lanexml.append(f'<bpmn:lane id="Lane_{pi}_{li}" name="{E(SHORT.get(ln, ln)) if multi else ""}">{refs}</bpmn:lane>')
            ly, lh = d.lane_y[ln]
            shapes.append(f'<bpmndi:BPMNShape id="Lane_{pi}_{li}_di" bpmnElement="Lane_{pi}_{li}" isHorizontal="true"><dc:Bounds x="40" y="{ly}" width="{d.W-50}" height="{lh}"/></bpmndi:BPMNShape>')
        for k, n in d.nodes.items():
            if lane2pool.get(nl.get(k)) != pi: continue
            t, nm = n["typ"], E(n["label"])
            outs = "".join(f"<bpmn:outgoing>F_{a}_{b}</bpmn:outgoing>" for (a, b, *_ ) in d.flows if a == k)
            ins = "".join(f"<bpmn:incoming>F_{a}_{b}</bpmn:incoming>" for (a, b, *_ ) in d.flows if b == k)
            assoc = "".join(f'<bpmn:dataOutputAssociation id="DA_{dd}_{k}"><bpmn:targetRef>{sid(dd)}</bpmn:targetRef></bpmn:dataOutputAssociation>' for (dd, tt) in d.assoc if tt == k)
            tag = {"task": "task", "service": "serviceTask", "user": "userTask", "start": "startEvent", "msgstart": "startEvent",
                   "end": "endEvent", "msgend": "endEvent", "link_out": "intermediateThrowEvent", "link_in": "intermediateCatchEvent",
                   "gwx": "exclusiveGateway", "gwp": "parallelGateway", "data": "dataObjectReference", "db": "dataStoreReference"}[t]
            inner = ins + outs + assoc
            if t == "msgstart": inner += f'<bpmn:messageEventDefinition id="MED_{k}"/>'
            if t == "msgend": inner += f'<bpmn:messageEventDefinition id="MED_{k}"/>'
            if t in ("link_out", "link_in"): inner += f'<bpmn:linkEventDefinition id="LED_{k}" name="{nm}"/>'
            if t == "data":
                els.append(f'<bpmn:dataObject id="DO_{k}"/><bpmn:dataObjectReference id="{sid(k)}" name="{nm}" dataObjectRef="DO_{k}"/>')
            elif t == "db":
                els.append(f'<bpmn:dataStoreReference id="{sid(k)}" name="{nm}"/>')
            else:
                els.append(f'<bpmn:{tag} id="{sid(k)}" name="{nm}">{inner}</bpmn:{tag}>')
            x, y = n["x"], n["y"]
            if t in ("task", "service", "user"): bx, by, bw, bh = x - n["w"]/2, y - n["h"]/2, n["w"], n["h"]
            elif t.startswith("gw"): bx, by, bw, bh = x - 25, y - 25, 50, 50
            elif t == "data": bx, by, bw, bh = x - 18, y - 25, 36, 50
            elif t == "db": bx, by, bw, bh = x - 25, y - 25, 50, 50
            else: bx, by, bw, bh = x - 18, y - 18, 36, 36
            f, st = COL[t]
            lab = ""
            if t.startswith("gw") and n["label"]:
                top = any((p[0][1] < y - 10 and abs(p[0][0]-x) < 5) or (p[-1][1] < y - 10 and abs(p[-1][0]-x) < 5) for p in d.fpts.values() if p)
                if not top: lab = f'<bpmndi:BPMNLabel><dc:Bounds x="{x-55}" y="{y-62}" width="110" height="30"/></bpmndi:BPMNLabel>'
                else: lab = f'<bpmndi:BPMNLabel><dc:Bounds x="{x-55}" y="{y+28}" width="110" height="28"/></bpmndi:BPMNLabel>'
            elif t not in ("task", "service", "user") and n["label"]:
                lab = f'<bpmndi:BPMNLabel><dc:Bounds x="{x-55}" y="{by+bh+4}" width="110" height="28"/></bpmndi:BPMNLabel>'
            shapes.append(f'<bpmndi:BPMNShape id="{sid(k)}_di" bpmnElement="{sid(k)}" bioc:fill="{f}" bioc:stroke="{st}" color:background-color="{f}" color:border-color="{st}"><dc:Bounds x="{bx}" y="{by}" width="{bw}" height="{bh}"/>{lab}</bpmndi:BPMNShape>')
        for (a, b, label, route) in d.flows:
            if lane2pool.get(nl.get(a)) != pi: continue
            els.append(f'<bpmn:sequenceFlow id="F_{a}_{b}" name="{E(label)}" sourceRef="{sid(a)}" targetRef="{sid(b)}"/>')
            wp = "".join(f'<di:waypoint x="{u}" y="{v}"/>' for u, v in d.fpts[(a, b)])
            lab = ""
            if label:
                P = d.fpts[(a, b)]
                if len(P) > 2: lx, ly = P[-2][0] + 8, P[-2][1] - 18
                elif abs(P[0][1]-P[1][1]) < 2: lx, ly = P[0][0] + 10, P[0][1] - 18
                else: lx, ly = P[0][0] + 6, P[0][1] + 6
                lab = f'<bpmndi:BPMNLabel><dc:Bounds x="{lx}" y="{ly}" width="24" height="14"/></bpmndi:BPMNLabel>'
            edges.append(f'<bpmndi:BPMNEdge id="F_{a}_{b}_di" bpmnElement="F_{a}_{b}">{wp}{lab}</bpmndi:BPMNEdge>')
        for (dd, tt) in d.assoc:
            if lane2pool.get(nl.get(tt)) != pi: continue
            A, B = d.nodes[tt], d.nodes[dd]
            sy = A["y"] + (A["h"] / 2 if B["y"] > A["y"] else -A["h"] / 2)
            ty = B["y"] + (-25 if B["y"] > A["y"] else 25)
            edges.append(f'<bpmndi:BPMNEdge id="DA_{dd}_{tt}_di" bpmnElement="DA_{dd}_{tt}"><di:waypoint x="{A["x"]+(B["x"]-A["x"])*0.3}" y="{sy}"/><di:waypoint x="{B["x"]}" y="{ty}"/></bpmndi:BPMNEdge>')
        procs.append(f'<bpmn:process id="{pid}" isExecutable="false"><bpmn:laneSet id="LS_{pi}">{"".join(lanexml)}</bpmn:laneSet>{"".join(els)}</bpmn:process>')
    msgs = []
    for (a, b, label, x) in d.msgs:
        msgs.append(f'<bpmn:messageFlow id="M_{a}_{b}" name="{E(label)}" sourceRef="{sid(a)}" targetRef="{sid(b)}"/>')
        wp = "".join(f'<di:waypoint x="{u}" y="{v}"/>' for u, v in d.mpts[(a, b)])
        P = d.mpts[(a, b)]; i = max(range(len(P)-1), key=lambda k: abs(P[k+1][1]-P[k][1]))
        mx, my = P[i][0], (P[i][1]+P[i+1][1])/2
        ml = f'<bpmndi:BPMNLabel><dc:Bounds x="{mx+5}" y="{my-8}" width="{8*len(label)+6}" height="14"/></bpmndi:BPMNLabel>' if label else ""
        edges.append(f'<bpmndi:BPMNEdge id="M_{a}_{b}_di" bpmnElement="M_{a}_{b}">{wp}{ml}</bpmndi:BPMNEdge>')
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<bpmn:definitions xmlns:bpmn="http://www.omg.org/spec/BPMN/20100524/MODEL" xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI" xmlns:dc="http://www.omg.org/spec/DD/20100524/DC" xmlns:di="http://www.omg.org/spec/DD/20100524/DI" xmlns:bioc="http://bpmn.io/schema/bpmn/biocolor/1.0" xmlns:color="http://www.omg.org/spec/BPMN/non-normative/color/1.0" id="Defs_1" targetNamespace="http://bpmn.io/schema/bpmn">
<bpmn:collaboration id="Collab_1" name="{E(name)}">{"".join(parts)}{"".join(msgs)}</bpmn:collaboration>
{"".join(procs)}
<bpmndi:BPMNDiagram id="Diag_1"><bpmndi:BPMNPlane id="Plane_1" bpmnElement="Collab_1">{"".join(shapes)}{"".join(edges)}</bpmndi:BPMNPlane></bpmndi:BPMNDiagram>
</bpmn:definitions>"""
