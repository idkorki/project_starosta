from svgkit import SVG, wrap, grid_bg
# ---------------- Use case ----------------
g = SVG(1400, 1000)
g.bg = grid_bg()
g.rect(330, 4, 330, 30, fill="#ffffff", stroke="#333", sw=1.4)
g.text(342, 24, "«system»  WMS ПЭК", 14, anchor="start", weight="bold", fill="#333")
g.rect(330, 34, 740, 946, fill="#ffffff", stroke="#333", sw=1.4)
g.text(700, 60, "ИС управления складом ответственного хранения", 16, weight="bold", fill="#333")
UC = {}
def uc(id, x, y, t):
    UC[id] = (x, y); g.ellipse(x, y, 140, 40, fill="#dae8fc", stroke="#6c8ebf", sw=1.4); g.mtext(x, y, t, 220, 14, fill="#1a1a1a")
A = {}
def actor(id, x, y, t, system=False):
    A[id] = (x, y)
    if system:
        g.rect(x - 75, y - 32, 150, 64, fill="#f5f5f5", stroke="#666")
        g.text(x, y - 12, "«system»", 12, style="italic"); g.mtext(x, y + 12, t, 140, 13)
        return
    g.circle(x, y - 38, 11, fill="#fff2cc", stroke="#d6b656", sw=1.5)
    g.line([(x, y - 27), (x, y + 6)], arrow=None, sw=1.5)
    g.line([(x - 18, y - 16), (x + 18, y - 16)], arrow=None, sw=1.5)
    g.line([(x - 15, y + 30), (x, y + 6), (x + 15, y + 30)], arrow=None, sw=1.5)
    g.mtext(x, y + 52, t, 150, 13)
L, R = 520, 880
uc("u1", L, 110, "Направить уведомление о поставке (ASN)")
uc("u2", R, 110, "Забронировать окно приёмки")
uc("u4", L, 220, "Создать заявку на отгрузку")
uc("u4b", R, 220, "Зарезервировать товар по FEFO")
uc("u3", L, 330, "Просматривать остатки и начисления")
uc("u5", L, 440, "Принять товар сканированием")
uc("u6", R, 440, "Сверить с уведомлением о поставке")
uc("u7", L, 550, "Зафиксировать расхождение")
uc("u8", R, 550, "Получить задание на размещение")
uc("u9", R, 660, "Отобрать товар по заданию")
uc("u10", L, 660, "Провести инвентаризацию по ячейкам")
uc("u11", R, 770, "Сформировать МХ-1, МХ-3, ЭТрН")
uc("u12", L, 880, "Просматривать KPI и отчёты")
uc("u13", R, 880, "Начислить плату за хранение")
uc("u14", L, 770, "Настроить тарифы клиента")
actor("a1", 120, 150, "Поклажедатель")
actor("a3", 120, 420, "Кладовщик-приёмщик")
actor("a2", 120, 590, "Менеджер по работе с клиентами")
actor("a4", 120, 730, "Оператор учёта")
actor("a5", 120, 880, "Начальник склада")
actor("b0", 1240, 170, "Старший смены")
actor("b1", 1240, 500, "Водитель погрузчика")
actor("b2", 1240, 650, "Комплектовщик")
actor("b3", 1240, 860, "Бухгалтер")
actor("s2", 1250, 360, "Оператор ЭДО / ГИС МТ", True)
def ln(a, u):
    ax, ay = A[a]; ux, uy = UC[u]
    off = 75 if a.startswith("s") else 25
    sx = ax + (off if ux > ax else -off)
    ex = ux - 140 if ux > ax else ux + 140
    g.line([(sx, ay), (ex, uy)], arrow=None, sw=1.2, stroke="#555")
for a, u in [("a1","u1"),("a1","u4"),("a1","u3"),("a3","u5"),("a3","u7"),("a2","u7"),("a2","u14"),("a4","u10"),("a5","u12"),
             ("b0","u2"),("b1","u8"),("b2","u9"),("b3","u13"),("s2","u11"),("s2","u6")]:
    ln(a, u)
# 1C as system actor near accountant
g.rect(1175, 930, 150, 50, fill="#f5f5f5", stroke="#666"); g.text(1250, 950, "«system»", 12, style="italic"); g.text(1250, 970, "1С:Бухгалтерия", 13)
g.line([(1175, 955), (R + 140, 880)], arrow=None, sw=1.1)
def rel(u1, u2, t):
    (x1, y1), (x2, y2) = UC[u1], UC[u2]
    if abs(y1 - y2) < 5:
        p0 = (x1 + 140, y1); p1 = (x2 - 140, y2)
    elif x1 == x2:
        p0 = (x1, y1 + (40 if y2 > y1 else -40)); p1 = (x2, y2 + (-40 if y2 > y1 else 40))
    else:
        p0 = (x1 + (100 if x2 > x1 else -100), y1 + (28 if y2 > y1 else -28)); p1 = (x2 + (-100 if x2 > x1 else 100), y2 + (-28 if y2 > y1 else 28))
    g.line([p0, p1], marker="open", dash="6,4", sw=1.1)
    if abs(p0[0]-p1[0]) < 5: g.text(p0[0] + 8, (p0[1] + p1[1]) / 2 + 4, t, 12, anchor="start", style="italic")
    else: g.text((p0[0] + p1[0]) / 2 + 4, (p0[1] + p1[1]) / 2 - 6, t, 12, anchor="middle", style="italic")
rel("u1", "u2", "«include»")
rel("u4", "u4b", "«include»")
rel("u5", "u6", "«include»")
rel("u7", "u5", "«extend»")
rel("u5", "u7", "«include»") if False else None
g.save("../img/usecase.svg")

# ---------------- ER ----------------
T = {
 "client": ["PK client_id SERIAL", "name VARCHAR(200)", "inn VARCHAR(12) UQ", "contract_no VARCHAR(30) UQ", "contract_date DATE", "contact_person VARCHAR(150)", "phone VARCHAR(20)", "email VARCHAR(100)"],
 "tariff": ["PK tariff_id SERIAL", "FK client_id INTEGER", "service VARCHAR(20)", "unit VARCHAR(20)", "price NUMERIC(10,2)", "valid_from DATE", "valid_to DATE"],
 "invoice": ["PK invoice_id SERIAL", "invoice_no VARCHAR(20) UQ", "FK client_id INTEGER", "period_start DATE", "period_end DATE", "amount NUMERIC(12,2)", "issued_at DATE", "paid_at DATE"],
 "receipt": ["PK receipt_id SERIAL", "receipt_no VARCHAR(20) UQ", "FK client_id INTEGER", "planned_at TIMESTAMPTZ", "arrived_at TIMESTAMPTZ", "accepted_at TIMESTAMPTZ", "vehicle_no VARCHAR(12)", "FK accepted_by INTEGER", "status VARCHAR(25)"],
 "shipment": ["PK shipment_id SERIAL", "shipment_no VARCHAR(20) UQ", "FK client_id INTEGER", "consignee VARCHAR(200)", "created_at TIMESTAMPTZ", "ship_by TIMESTAMPTZ", "shipped_at TIMESTAMPTZ", "status VARCHAR(20)"],
 "sku": ["PK sku_id SERIAL", "FK client_id INTEGER", "article VARCHAR(40)", "name VARCHAR(200)", "barcode VARCHAR(14)", "temp_mode VARCHAR(10)", "pallet_qty INTEGER", "unit_weight_kg NUMERIC(8,3)", "shelf_days INTEGER", "is_marked BOOLEAN"],
 "receipt_line": ["PF receipt_id INTEGER", "PF sku_id INTEGER", "qty_planned INTEGER", "qty_accepted INTEGER"],
 "pallet": ["PK pallet_id SERIAL", "sscc CHAR(18) UQ", "FK receipt_id INTEGER", "FK sku_id INTEGER", "FK cell_id INTEGER", "qty INTEGER", "batch VARCHAR(20)", "best_before DATE", "placed_at TIMESTAMPTZ", "shipped_at TIMESTAMPTZ", "status VARCHAR(15)"],
 "shipment_line": ["PF shipment_id INTEGER", "PF sku_id INTEGER", "qty_ordered INTEGER", "qty_picked INTEGER"],
 "employee": ["PK employee_id SERIAL", "full_name VARCHAR(150)", "position VARCHAR(60)", "badge_no VARCHAR(10) UQ", "is_active BOOLEAN"],
 "movement": ["PK movement_id BIGSERIAL", "FK pallet_id INTEGER", "op_type VARCHAR(15)", "FK from_cell_id INTEGER", "FK to_cell_id INTEGER", "qty INTEGER", "FK shipment_id INTEGER", "FK employee_id INTEGER", "op_time TIMESTAMPTZ"],
 "cell": ["PK cell_id SERIAL", "FK zone_id INTEGER", "address VARCHAR(15) UQ", "tier SMALLINT", "max_weight_kg NUMERIC(7,1)", "is_blocked BOOLEAN"],
 "zone": ["PK zone_id SERIAL", "code VARCHAR(10) UQ", "name VARCHAR(100)", "temp_mode VARCHAR(10)", "zone_type VARCHAR(15)"],
}
POS = {"client": (20, 20), "tariff": (20, 260), "invoice": (20, 480),
       "receipt": (350, 20), "shipment": (350, 280), "sku": (350, 520),
       "receipt_line": (680, 20), "pallet": (680, 170), "shipment_line": (680, 470), "employee": (680, 620),
       "movement": (1010, 20), "cell": (1010, 290), "zone": (1010, 490)}
BW, RH = 280, 21
g = SVG(1310, 800)
g.bg = grid_bg("#17181d", "#2f323c", step=16, dots=True)
HC = {"client": "#e05d5d", "tariff": "#e05d5d", "invoice": "#e05d5d", "receipt": "#d98b2b", "receipt_line": "#d98b2b",
      "shipment": "#3c8de0", "shipment_line": "#3c8de0", "sku": "#9b6cd9", "pallet": "#36a96b", "movement": "#36a96b",
      "cell": "#36a96b", "zone": "#36a96b", "employee": "#8b93a7"}
LC = "#8b93a7"
rows = {}
for t, cols in T.items():
    x, y = POS[t]; h = 30 + RH * len(cols)
    g.add(f'<rect x="{x+3}" y="{y+4}" width="{BW}" height="{h}" rx="6" fill="#000" opacity=".35"/>')
    g.rect(x, y, BW, h, rx=6, fill="#23252d", stroke="#3a3d48", sw=1.2)
    g.add(f'<path d="M{x} {y+30}V{y+6}a6 6 0 0 1 6 -6H{x+BW-6}a6 6 0 0 1 6 6V{y+30}z" fill="#2b2e38"/>')
    g.add(f'<rect x="{x}" y="{y}" width="{BW}" height="4" rx="2" fill="{HC[t]}"/>')
    g.text(x + 12, y + 21, t, 14, anchor="start", weight="bold", fill="#f1f3f7")
    for i, c in enumerate(cols):
        yy = y + 30 + RH * i
        if i: g.line([(x + 1, yy), (x + BW - 1, yy)], arrow=None, sw=0.6, stroke="#30333d")
        parts = c.split(" ")
        key = parts[0] if parts[0] in ("PK", "FK", "PF") else ""
        rest = parts[1:] if key else parts
        if key == "PF": g.text(x + 10, yy + 15, "PK", 10, anchor="start", weight="bold", fill="#f2b632"); rest = rest[:1] + [rest[1] + " fk"]
        if key == "PK": g.text(x + 10, yy + 15, "PK", 10, anchor="start", weight="bold", fill="#f2b632")
        if key == "FK": g.text(x + 10, yy + 15, "FK", 10, anchor="start", weight="bold", fill="#6fb1ff")
        g.text(x + 34, yy + 15, rest[0], 12.5, anchor="start", weight="bold" if key in ("PK", "PF") else "normal", fill="#e6e8ee")
        g.text(x + BW - 8, yy + 15, " ".join(rest[1:]).lower(), 11, anchor="end", fill="#8f97a8")
        rows[(t, rest[0])] = (x, yy + RH / 2)
def rel(child, fk, parent, pk):
    cx, cy = rows[(child, fk)]; px, py = rows[(parent, pk)]
    if px > cx: a = (cx + BW, cy); b = (px, py)
    elif px < cx: a = (cx, cy); b = (px + BW, py)
    else:
        a = (cx, cy); b = (px, py)
        g.line([a, (cx - 14, cy), (cx - 14, py), b], arrow=None, sw=1.3, stroke=LC)
        g.text(cx - 4, cy - 3, "∞", 13, anchor="end", fill="#cfd5e2"); g.text(px - 4, py - 3, "1", 12, anchor="end", fill="#cfd5e2"); return
    mx = (a[0] + b[0]) / 2
    g.line([a, (mx, a[1]), (mx, b[1]), b], arrow=None, sw=1.3, stroke=LC)
    g.text(a[0] + (8 if b[0] > a[0] else -8), a[1] - 4, "∞", 13, anchor="middle", fill="#cfd5e2")
    g.text(b[0] + (-8 if b[0] > a[0] else 8), b[1] - 4, "1", 12, anchor="middle", fill="#cfd5e2")
for c, f, p, k in [("tariff", "client_id", "client", "client_id"), ("invoice", "client_id", "client", "client_id"),
                   ("receipt", "client_id", "client", "client_id"), ("shipment", "client_id", "client", "client_id"), ("sku", "client_id", "client", "client_id"),
                   ("receipt", "accepted_by", "employee", "employee_id"),
                   ("receipt_line", "receipt_id", "receipt", "receipt_id"), ("receipt_line", "sku_id", "sku", "sku_id"),
                   ("pallet", "receipt_id", "receipt", "receipt_id"), ("pallet", "sku_id", "sku", "sku_id"), ("pallet", "cell_id", "cell", "cell_id"),
                   ("shipment_line", "shipment_id", "shipment", "shipment_id"), ("shipment_line", "sku_id", "sku", "sku_id"),
                   ("movement", "pallet_id", "pallet", "pallet_id"), ("movement", "from_cell_id", "cell", "cell_id"), ("movement", "to_cell_id", "cell", "cell_id"),
                   ("movement", "employee_id", "employee", "employee_id"),
                   ("cell", "zone_id", "zone", "zone_id")]:
    rel(c, f, p, k)
(mx_, my_), (sx_, sy_) = rows[("movement", "shipment_id")], rows[("shipment", "shipment_id")]
g.line([(mx_, my_), (994, my_), (994, 452), (668, 452), (668, sy_), (sx_ + BW, sy_)], arrow=None, sw=1.3, stroke=LC)
g.text(mx_ - 8, my_ - 4, "∞", 13, anchor="middle", fill="#cfd5e2"); g.text(sx_ + BW + 8, sy_ - 4, "1", 12, anchor="middle", fill="#cfd5e2")
g.save("../img/er.svg")
