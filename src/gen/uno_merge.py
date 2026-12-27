import sys, subprocess, time, uno, os
from com.sun.star.beans import PropertyValue
def P(n, v):
    p = PropertyValue(); p.Name = n; p.Value = v; return p
body, out, outpdf = map(os.path.abspath, sys.argv[1:4]); tpls = [os.path.abspath(x) for x in sys.argv[4:]]
proc = subprocess.Popen(["soffice", "--headless", "--invisible", "--norestore", "--accept=socket,host=localhost,port=2084;urp;"])
for _ in range(60):
    try:
        local = uno.getComponentContext()
        res = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
        ctx = res.resolve("uno:socket,host=localhost,port=2084;urp;StarOffice.ComponentContext"); break
    except Exception: time.sleep(1)
desk = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
doc = desk.loadComponentFromURL(uno.systemPathToFileUrl(tpls[0]), "_blank", 0, (P("Hidden", True),))
text = doc.getText()
from com.sun.star.text.ControlCharacter import PARAGRAPH_BREAK
for f in tpls[1:] + [body]:
    cur = text.createTextCursor(); cur.gotoEnd(False)
    text.insertControlCharacter(cur, PARAGRAPH_BREAK, False)
    cur.gotoEnd(False)
    cur.setPropertyValue("BreakType", uno.Enum("com.sun.star.style.BreakType", "PAGE_BEFORE"))
    cur.insertDocumentFromURL(uno.systemPathToFileUrl(f), (P("FilterName", "MS Word 2007 XML"),))
idx = doc.getDocumentIndexes()
for i in range(idx.getCount()): idx.getByIndex(i).update()
doc.storeToURL(uno.systemPathToFileUrl(out), (P("FilterName", "MS Word 2007 XML"),))
doc.storeToURL(uno.systemPathToFileUrl(outpdf), (P("FilterName", "writer_pdf_Export"),))
doc.close(True)
try: desk.terminate()
except Exception: pass
proc.wait(timeout=30)
