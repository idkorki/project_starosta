import zipfile, re, sys, html
src, dst = sys.argv[1], sys.argv[2]
V = {"Фамилия И.О. студента": "Никитенко Е.Р.", "Фамилия И.О. обучающегося": "Никитенко Е.Р.",
     "Полное ФИО студента в дательном падеже": "Никитенко Екатерине Романовне",
     "Фамилия И.О. студента (в родительном падеже)": "Никитенко Е.Р.",
     "Наименование предметной области": "складская логистика и ответственное хранение",
     "Фамилия И.О. руководителя практики от кафедры": "Супрун А.П."}
zin = zipfile.ZipFile(src)
x = zin.read("content.xml").decode()
cnt = {}
def rep(m):
    d = html.unescape(m.group(2))
    if d in V:
        cnt[d] = cnt.get(d, 0) + 1
        return m.group(1) + html.escape(V[d], quote=False) + m.group(4)
    return m.group(0)
x = re.sub(r'(<text:text-input text:description="([^"]*)"[^>]*>)(.*?)(</text:text-input>)', rep, x, flags=re.S)
n0 = len(re.findall(r'(<text:span[^>]*>)?Преддипломная(</text:span>)?(?= практика)', x))
x = re.sub(r'(<text:span[^>]*>)?Преддипломная(</text:span>)?(?= практика)', lambda m: (m.group(1) or "") + "Учебная" + (m.group(2) or ""), x)
print(dst, cnt, "fix:", n0)
with zipfile.ZipFile(dst, "w") as zo:
    for i in zin.infolist():
        data = x.encode() if i.filename == "content.xml" else zin.read(i.filename)
        if i.filename == "META-INF/manifest.xml":
            data = data.replace(b"opendocument.text-template", b"opendocument.text")
        if i.filename == "mimetype":
            data = b"application/vnd.oasis.opendocument.text"; zo.writestr(i, data, compress_type=zipfile.ZIP_STORED)
        else: zo.writestr(i, data, compress_type=zipfile.ZIP_DEFLATED)
