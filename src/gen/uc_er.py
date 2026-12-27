from svgkit import SVG, wrap, grid_bg
# ---------------- Use case ----------------
g = SVG(1400, 1000)
g.bg = grid_bg()
g.rect(330, 4, 330, 30, fill="#ffffff", stroke="#333", sw=1.4)
g.text(342, 24, "«system»  TMS Globaltruck", 14, anchor="start", weight="bold", fill="#333")
g.rect(330, 34, 740, 946, fill="#ffffff", stroke="#333", sw=1.4)
g.text(700, 60, "ИС управления междугородними перевозками", 16, weight="bold", fill="#333")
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
uc("u1", L, 110, "Подать заявку на перевозку")
uc("u2", R, 110, "Рассчитать ставку по тарифу")
uc("u4", L, 220, "Подписать договор-заявку")
uc("u3", R, 220, "Согласовать индивидуальную ставку")
uc("u10", L, 330, "Отслеживать рейс и ETA")
uc("u5", L, 440, "Подобрать ТС и водителя")
uc("u6", R, 400, "Назначить привлечённого перевозчика")
uc("u11", L, 550, "Обработать отклонение рейса")
uc("u7", R, 510, "Оформить ЭТрН и ЭПЛ")
uc("u8", R, 620, "Подписать ЭПЛ после осмотров")
uc("u9", R, 730, "Отмечать статусы рейса")
uc("u12", R, 860, "Закрыть рейс, сформировать УПД")
uc("u13", L, 860, "Просматривать KPI и отчёты")
actor("a1", 120, 150, "Грузоотправитель")
actor("a2", 120, 330, "Менеджер по работе с клиентами")
actor("a3", 120, 560, "Логист")
actor("a4", 120, 830, "Начальник отдела логистики")
actor("b1", 1240, 330, "Привлечённый перевозчик")
actor("b2", 1240, 570, "Механик ОТК, медработник")
actor("b3", 1240, 730, "Водитель-экспедитор")
actor("b4", 1240, 870, "Бухгалтер")
actor("s1", 120, 450, "GPS-мониторинг", True)
actor("s2", 1250, 450, "Оператор ЭДО / ГИС ЭПД", True)
actor("s3", 1080 + 0, 960, "", True) if False else None
def ln(a, u):
    ax, ay = A[a]; ux, uy = UC[u]
    off = 75 if a.startswith("s") else 25
    sx = ax + (off if ux > ax else -off)
    ex = ux - 140 if ux > ax else ux + 140
    g.line([(sx, ay), (ex, uy)], arrow=None, sw=1.2, stroke="#555")
for a, u in [("a1","u1"),("a1","u4"),("a1","u10"),("a2","u4"),("a2","u3"),("a3","u5"),("a3","u11"),("a3","u10"),("a3","u7"),("a4","u13"),
             ("b1","u6"),("b2","u8"),("b3","u9"),("b4","u12"),("s1","u10"),("s2","u7"),("s2","u8")]:
    ln(a, u)
# 1C as system actor near accountant
g.rect(1175, 930, 150, 50, fill="#f5f5f5", stroke="#666"); g.text(1250, 950, "«system»", 12, style="italic"); g.text(1250, 970, "1С:Бухгалтерия", 13)
g.line([(1175, 955), (R + 140, 870)], arrow=None, sw=1.1)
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
rel("u3", "u2", "«extend»")
rel("u6", "u5", "«extend»")
rel("u5", "u7", "«include»") if False else None
g.save("../img/usecase.svg")

# ---------------- ER ----------------
T = {
 "client": ["PK client_id SERIAL", "name VARCHAR(200)", "inn VARCHAR(12) UQ", "kpp VARCHAR(9)", "contact_person VARCHAR(150)", "phone VARCHAR(20)", "email VARCHAR(100)"],
 "location": ["PK location_id SERIAL", "city VARCHAR(100)", "region VARCHAR(100)", "address VARCHAR(255)", "latitude NUMERIC(9,6)", "longitude NUMERIC(9,6)"],
 "body_type": ["PK body_type_id SERIAL", "name VARCHAR(50) UQ"],
 "cargo_order": ["PK order_id SERIAL", "order_number VARCHAR(20) UQ", "FK client_id INTEGER", "created_at TIMESTAMPTZ", "FK load_location_id INTEGER", "FK unload_location_id INTEGER", "FK body_type_id INTEGER", "load_date DATE", "deliver_by TIMESTAMPTZ", "cargo_name VARCHAR(200)", "weight_kg NUMERIC(9,2)", "volume_m3 NUMERIC(6,2)", "price NUMERIC(12,2)", "status VARCHAR(20)"],
 "invoice": ["PK invoice_id SERIAL", "FK order_id INTEGER UQ", "invoice_number VARCHAR(20)", "amount NUMERIC(12,2)", "issued_at DATE", "paid_at DATE"],
 "trip": ["PK trip_id SERIAL", "FK order_id INTEGER", "FK vehicle_id INTEGER", "FK trailer_id INTEGER", "FK driver_id INTEGER", "FK carrier_id INTEGER", "distance_km NUMERIC(7,1)", "planned_departure TIMESTAMPTZ", "planned_arrival TIMESTAMPTZ", "actual_departure TIMESTAMPTZ", "actual_arrival TIMESTAMPTZ", "eta TIMESTAMPTZ", "status VARCHAR(20)"],
 "trip_event": ["PK event_id BIGSERIAL", "FK trip_id INTEGER", "event_time TIMESTAMPTZ", "event_type VARCHAR(30)", "source VARCHAR(20)", "comment TEXT"],
 "waybill": ["PK waybill_id SERIAL", "FK trip_id INTEGER UQ", "waybill_number VARCHAR(20)", "issued_at TIMESTAMPTZ", "med_check_at TIMESTAMPTZ", "tech_check_at TIMESTAMPTZ", "odometer_start INTEGER", "odometer_end INTEGER"],
 "transport_doc": ["PK doc_id SERIAL", "FK trip_id INTEGER UQ", "doc_number VARCHAR(30)", "created_at TIMESTAMPTZ", "shipper_signed_at TIMESTAMPTZ", "consignee_signed_at TIMESTAMPTZ", "status VARCHAR(20)"],
 "vehicle": ["PK vehicle_id SERIAL", "reg_number VARCHAR(12) UQ", "model VARCHAR(100)", "year_made SMALLINT", "tachograph VARCHAR(30)", "is_active BOOLEAN"],
 "trailer": ["PK trailer_id SERIAL", "reg_number VARCHAR(12) UQ", "FK body_type_id INTEGER", "capacity_kg NUMERIC(9,2)", "volume_m3 NUMERIC(6,2)", "is_active BOOLEAN"],
 "driver": ["PK driver_id SERIAL", "full_name VARCHAR(150)", "license_number VARCHAR(20) UQ", "license_until DATE", "phone VARCHAR(20)", "is_active BOOLEAN"],
 "carrier": ["PK carrier_id SERIAL", "name VARCHAR(200)", "inn VARCHAR(12) UQ", "phone VARCHAR(20)", "checked_at DATE", "rating NUMERIC(3,2)"],
}
POS = {"client": (20, 20), "location": (20, 250), "body_type": (20, 470), "cargo_order": (330, 20), "invoice": (330, 400),
       "trip": (660, 20), "trip_event": (660, 380), "waybill": (660, 580), "transport_doc": (330, 580),
       "vehicle": (990, 20), "trailer": (990, 200), "driver": (990, 380), "carrier": (990, 560)}
BW, RH = 280, 21
g = SVG(1290, 830)
g.bg = grid_bg("#17181d", "#2f323c", step=16, dots=True)
HC = {"client": "#e05d5d", "location": "#e05d5d", "body_type": "#e05d5d", "cargo_order": "#d98b2b", "invoice": "#d98b2b",
      "trip": "#3c8de0", "trip_event": "#3c8de0", "waybill": "#3c8de0", "transport_doc": "#3c8de0",
      "vehicle": "#36a96b", "trailer": "#36a96b", "driver": "#36a96b", "carrier": "#9b6cd9"}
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
        key = parts[0] if parts[0] in ("PK", "FK") else ""
        rest = parts[1:] if key else parts
        if key == "PK": g.text(x + 10, yy + 15, "PK", 10, anchor="start", weight="bold", fill="#f2b632")
        if key == "FK": g.text(x + 10, yy + 15, "FK", 10, anchor="start", weight="bold", fill="#6fb1ff")
        g.text(x + 34, yy + 15, rest[0], 12.5, anchor="start", weight="bold" if key == "PK" else "normal", fill="#e6e8ee")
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
for c, f, p, k in [("cargo_order", "client_id", "client", "client_id"), ("cargo_order", "load_location_id", "location", "location_id"),
                   ("cargo_order", "unload_location_id", "location", "location_id"), ("cargo_order", "body_type_id", "body_type", "body_type_id"),
                   ("trip", "order_id", "cargo_order", "order_id"), ("trip", "vehicle_id", "vehicle", "vehicle_id"), ("trip", "trailer_id", "trailer", "trailer_id"),
                   ("trip", "driver_id", "driver", "driver_id"), ("trip", "carrier_id", "carrier", "carrier_id"),
                   ("trip_event", "trip_id", "trip", "trip_id"), ("waybill", "trip_id", "trip", "trip_id"), ("transport_doc", "trip_id", "trip", "trip_id"),
                   ("invoice", "order_id", "cargo_order", "order_id")]:
    rel(c, f, p, k)
tx, ty = rows[("trailer", "body_type_id")]; bx_, by_ = rows[("body_type", "body_type_id")]
g.line([(tx, ty), (972, ty), (972, 815), (310, 815), (310, by_), (bx_ + BW, by_)], arrow=None, sw=1.3, stroke=LC)
g.text(962, ty - 4, "∞", 13, fill="#cfd5e2"); g.text(318, by_ - 4, "1", 12, fill="#cfd5e2")
g.save("../img/er.svg")
