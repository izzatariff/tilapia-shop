const { chromium } = require('playwright'); const path = require('path');
(async () => { const [i, o] = process.argv.slice(2); const b = await chromium.launch(); const p = await b.newPage();
 await p.goto('file://' + path.resolve(i)); await p.pdf({ path: o, format: 'A4', printBackground: true,
 displayHeaderFooter: true, headerTemplate: '<div></div>',
 footerTemplate: '<div style="font-size:7px;width:100%;text-align:center;color:#b00000">TIL-PILOT-EL-DBR-001 Rev 00 - PRELIMINARY - FOR ENGINEERING REVIEW - page <span class="pageNumber"></span> / <span class="totalPages"></span></div>',
 margin: { top: '14mm', bottom: '16mm', left: '12mm', right: '12mm' } }); await b.close(); })();
