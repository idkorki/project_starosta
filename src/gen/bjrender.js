const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const B = path.resolve(__dirname, '../../bj/node_modules/bpmn-js/dist');
(async () => {
  const br = await chromium.launch();
  for (const n of process.argv.slice(2)) {
    const xml = fs.readFileSync(path.resolve(__dirname, `../img/${n}.bpmn`), 'utf8');
    const pg = await br.newPage({ viewport: { width: 2400, height: 1400 }, deviceScaleFactor: 2 });
    await pg.setContent(`<html><head><style>${fs.readFileSync(B + '/assets/diagram-js.css', 'utf8')}${fs.readFileSync(B + '/assets/bpmn-js.css', 'utf8')}
     body{margin:0;background:#fff;font-family:Arial} #c{width:2400px;height:1400px}</style></head><body><div id="c"></div></body></html>`);
    await pg.addScriptTag({ content: fs.readFileSync(B + '/bpmn-viewer.development.js', 'utf8') });
    const res = await pg.evaluate(async (xml) => {
      const v = new BpmnJS({ container: '#c', textRenderer: { defaultStyle: { fontSize: 11, lineHeight: 1.15 }, externalStyle: { fontSize: 11 } } });
      const r = await v.importXML(xml);
      const { svg } = await v.saveSVG();
      return { svg, w: r.warnings.map(w => w.message) };
    }, xml);
    if (res.w.length) console.log(n, res.w.slice(0, 5));
    fs.writeFileSync(path.resolve(__dirname, `../img/${n}.svg`), res.svg);
    const p2 = await br.newPage({ deviceScaleFactor: 2 });
    await p2.setContent(`<html><body style="margin:0;background:#fff">${res.svg}</body></html>`);
    const el = await p2.$('svg'); await el.screenshot({ path: path.resolve(__dirname, `../img/${n}.png`) });
  }
  await br.close();
})();
