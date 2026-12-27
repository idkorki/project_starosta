import sys, copy
from docx import Document
from docx.oxml.ns import qn
from docxcompose.composer import Composer
out, body, tpls = sys.argv[1], sys.argv[2], sys.argv[3:]
master = Document(body)
comp = Composer(master)
b = master.element.body
pos = 0
for f in tpls:
    d = Document(f)
    sect = copy.deepcopy(d.element.body.find(qn('w:sectPr')))
    for r in sect.findall(qn('w:headerReference')) + sect.findall(qn('w:footerReference')):
        sect.remove(r)
    n0 = len(b)
    comp.insert(pos, d)
    pos += len(b) - n0
    # section break paragraph carrying the template's page settings
    p = master.add_paragraph()._p
    b.remove(p)
    pPr = p.get_or_add_pPr(); pPr.append(sect)
    b.insert(pos, p); pos += 1
comp.save(out)
