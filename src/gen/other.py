from svgkit import SVG, wrap, render, idef0_frame

# ---------------- WBS / org structure ----------------
g = SVG(1120, 640)
g.ac = "#8c8c8c"
STY = {0: ("#f07f1a", "#c75f00", "#fff"), 1: ("#ffc93c", "#e3a300", "#3a2a00"), 2: ("#fff4cf", "#f0bf3a", "#3a2a00")}
def icon(x, y, col, kind):
    if kind == 0:   # building
        g.add(f'<g fill="none" stroke="{col}" stroke-width="1.6"><rect x="{x-8}" y="{y-9}" width="16" height="18" rx="1"/><path d="M{x-4} {y-5}h2M{x+2} {y-5}h2M{x-4} {y}h2M{x+2} {y}h2M{x-2} {y+9}v-4h4v4"/></g>')
    elif kind == 1:  # people
        g.add(f'<g fill="{col}"><circle cx="{x-4}" cy="{y-4}" r="3.6"/><circle cx="{x+5}" cy="{y-5}" r="3"/><path d="M{x-11} {y+8}a7 6 0 0 1 14 0z"/><path d="M{x+1} {y+6}a5.5 5 0 0 1 11 0z" opacity=".7"/></g>')
    else:            # person
        g.add(f'<g fill="{col}"><circle cx="{x}" cy="{y-4}" r="4.2"/><path d="M{x-8} {y+9}a8 7 0 0 1 16 0z"/></g>')
def box(x, y, w, h, t, fs=14, bold=False, fill="#fff", lvl=2):
    f, st, tc = STY[lvl]
    g.add(f'<rect x="{x-w/2+2}" y="{y-h/2+3}" width="{w}" height="{h}" rx="9" fill="#000" opacity=".08"/>')
    g.rect(x - w / 2, y - h / 2, w, h, rx=9, fill=f, stroke=st, sw=1.6)
    icon(x - w / 2 + 17, y, tc if lvl == 0 else st if lvl == 2 else "#8a5a00", lvl)
    g.mtext(x + 13, y, t, w - 56, fs, weight="bold" if bold else "normal", fill=tc)
g.line([(560, 75), (560, 110)], arrow=None, stroke="#9a9a9a", sw=2)
box(560, 45, 300, 60, "Директор подразделения", 16, True, lvl=0)
depts = [
    ("Коммерческий отдел", ["Коммерческий директор", "Менеджеры по работе с клиентами (3)"]),
    ("Отдел логистики", ["Начальник отдела логистики", "Логисты (диспетчеры по перевозкам) (4)"]),
    ("Служба эксплуатации автопарка", ["Начальник автоколонны", "Механики ОТК (2)", "Медработник (1)", "Водители-экспедиторы (64)"]),
    ("Финансовая служба", ["Главный бухгалтер", "Бухгалтер по расчётам (2)"]),
    ("Служба безопасности", ["Специалист по проверке контрагентов (1)"]),
    ("ИТ-служба", ["Системный администратор (1)"]),
]
xs = [95 + i * 186 for i in range(6)]
g.line([(xs[0], 110), (xs[-1], 110)], arrow=None, stroke="#9a9a9a", sw=2)
for x, (d, posts) in zip(xs, depts):
    g.line([(x, 110), (x, 135)], arrow=None, stroke="#9a9a9a", sw=2)
    box(x, 170, 172, 70, d, 13.5, True, lvl=1)
    y = 205
    for i, p in enumerate(posts):
        g.line([(x, y), (x, y + 25)], arrow=None, stroke="#9a9a9a", sw=2)
        box(x, y + 25 + 40, 172, 80, p, 13.5)
        y += 25 + 80
g.save("../img/wbs.svg")

# ---------------- IDEF0 A-0 ----------------
g = SVG(1300, 740)
bx, by, bw, bh = 520, 270, 360, 200
g.rect(bx + 4, by + 4, bw, bh, fill="#d9d2a6", stroke="none", sw=0); g.rect(bx, by, bw, bh, fill="#fff8c4", sw=2)
g.mtext(bx + bw / 2, by + bh / 2 - 10, "Управлять междугородней перевозкой груза", bw - 40, 20, weight="bold")
g.text(bx + bw - 10, by + bh - 10, "A0", 15, anchor="end")
for i, t in enumerate(["Заявка грузоотправителя", "Сведения о парке ТС и водителях", "Данные GPS-мониторинга"]):
    y = by + 50 + i * 50
    g.line([(310, y), (bx, y)]); g.text(302, y + 5, t, 14, anchor="end")
for i, t in enumerate(["Исполненный рейс (груз доставлен)", "Подписанные ЭТрН и ЭПЛ", "Счёт и УПД", "Отчётность и KPI"]):
    y = by + 40 + i * 40
    g.line([(bx + bw, y), (bx + bw + 60, y)]); g.text(bx + bw + 66, y + 5, t, 14, anchor="start")
for i, t in enumerate(["Устав автомобильного транспорта (259-ФЗ)", "Правила перевозок грузов (ПП РФ № 2200)", "Режим труда и отдыха водителей (Приказ № 424)", "Договор и тарифы"]):
    x = bx + 45 + i * 90; y0 = 60 + (3 - i) * 40
    g.line([(x, y0), (x, by)]); g.text(x + 8, y0 - 8, t, 14, anchor="end")
for i, t in enumerate(["Персонал перевозчика", "Информационная система TMS", "Парк ТС", "Оператор ЭДО / ГИС ЭПД"]):
    x = bx + 45 + i * 90; yy = by + bh + 50 + i * 40
    g.line([(x, yy), (x, by + bh)]); g.text(x + 8, yy + 18, t, 14, anchor="end")
idef0_frame(g, "A-0", "Управлять междугородней перевозкой груза", 1).save("../img/idef0_a0.svg")

# ---------------- IDEF0 A0 decomposition ----------------
g = SVG(1640, 900)
names = ["Принять и оценить заявку", "Спланировать рейс и назначить ресурсы", "Оформить перевозочные документы", "Контролировать исполнение рейса", "Закрыть рейс и выполнить расчёты"]
ctrl = ["Договор, тарифы", "Приказ № 424 (РТО)", "259-ФЗ, ПП РФ № 2200", "Регламент контроля рейса", "Договор, учётная политика"]
mech = ["Менеджер, ИС TMS", "Логист, ИС TMS", "Логист, механик, медработник, оператор ЭДО", "Логист, водитель, GPS-мониторинг", "Бухгалтер, ИС TMS, 1С"]
W, H = 210, 110
pos = [(230 + i * 235, 150 + i * 125) for i in range(5)]
for i, ((x, y), n) in enumerate(zip(pos, names)):
    g.rect(x + 4, y + 4, W, H, fill="#d9d2a6", stroke="none", sw=0); g.rect(x, y, W, H, fill="#fff8c4", sw=1.8)
    g.mtext(x + W / 2, y + H / 2 - 6, n, W - 24, 16, weight="bold")
    g.text(x + W - 8, y + H - 8, f"A{i+1}", 14, anchor="end")
    cx_ = x + 150
    g.line([(cx_, 45), (cx_, y)]); g.text(cx_ - 140, 32, ctrl[i], 13, anchor="start")
    mx = x + 40
    g.line([(mx, 800), (mx, y + H)])
    g.mtext(mx, 830 + (i % 2) * 34, mech[i], 220, 13)
mid = ["Согласованная заявка", "План рейса", "ЭТрН, ЭПЛ", "Данные о рейсе"]
for i in range(4):
    (x, y), (x2, y2) = pos[i], pos[i + 1]
    sy = y + H / 2 + 10; ty = y2 + H / 2 - 10
    g.line([(x + W, sy), (x + W + 20, sy), (x + W + 20, ty), (x2, ty)])
    g.text(x + W + 26, sy - 6, mid[i], 12.5, anchor="start")
g.line([(30, pos[0][1] + 45), (pos[0][0], pos[0][1] + 45)]); g.text(30, pos[0][1] + 38, "Заявка грузоотправителя", 13, anchor="start")
g.line([(30, pos[1][1] + 85), (pos[1][0], pos[1][1] + 85)]); g.text(30, pos[1][1] + 78, "Сведения о парке ТС и водителях", 13, anchor="start")
g.line([(30, pos[3][1] + 85), (pos[3][0], pos[3][1] + 85)]); g.text(30, pos[3][1] + 78, "Данные GPS-мониторинга", 13, anchor="start")
x4, y4 = pos[3]; x2_, y2_ = pos[1]
g.line([(x4 + 100, y4), (x4 + 100, y2_ + H / 2 + 30), (x2_ + W, y2_ + H / 2 + 30)], dash="7,4")
g.text(x2_ + W + 250, y2_ + H / 2 + 24, "Отклонение: перепланировать рейс", 12.5, anchor="start", style="italic")
x5, y5 = pos[4]
for i, t in enumerate(["Исполненный рейс", "Подписанные ЭТрН и ЭПЛ", "Счёт и УПД", "Отчётность и KPI"]):
    yy = y5 + 20 + i * 24
    g.line([(x5 + W, yy), (x5 + W + 50, yy)]); g.text(x5 + W + 56, yy + 5, t, 13, anchor="start")
idef0_frame(g, "A0", "Управлять междугородней перевозкой груза", 2).save("../img/idef0_a1.svg")
