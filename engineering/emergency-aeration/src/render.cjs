// usage: node render.js in.svg out.pdf out.png [scale]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const [svgPath, pdfPath, pngPath, scale] = process.argv.slice(2);
  const svg = fs.readFileSync(svgPath, 'utf8');
  const html = `<!DOCTYPE html><html><head><style>@page{size:420mm 297mm;margin:0}html,body{margin:0;padding:0}svg{display:block;width:420mm;height:297mm}</style></head><body>${svg.replace(/^<\?xml[^>]*>/, '')}</body></html>`;
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1588, height: 1123 }, deviceScaleFactor: parseFloat(scale || '2') });
  await p.setContent(html);
  if (pdfPath !== '-') await p.pdf({ path: pdfPath, width: '420mm', height: '297mm', printBackground: true, pageRanges: '1' });
  if (pngPath !== '-') await p.screenshot({ path: pngPath, clip: { x: 0, y: 0, width: 1588, height: 1123 } });
  await b.close();
})();
