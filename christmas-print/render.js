// Renders card.html to print PDFs and PNG previews. Run after build.py.
const { chromium } = require('playwright');
const path = require('path');
const url = 'file://' + path.join(__dirname, 'card.html');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage();
  for (const [q, out, w, h] of [
    ['', 'adore-him-card-print.pdf', '3.25in', '5.25in'], ['?trim', 'adore-him-card-3x5.pdf', '3in', '5in'],
    ['?single', 'adore-him-card-single-print.pdf', '3.25in', '5.25in'], ['?single&trim', 'adore-him-card-single-3x5.pdf', '3in', '5in'],
    ['?all', 'adore-him-card-single-all-print.pdf', '3.25in', '5.25in'], ['?all&trim', 'adore-him-card-single-all-3x5.pdf', '3in', '5in']]) {
    await p.goto(url + q, { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
    await p.pdf({ path: path.join(__dirname, out), width: w, height: h, printBackground: true, preferCSSPageSize: true });
  }
  // previews: trimmed 3x5 at 300 dpi, plus a guides view for checking margins
  const pv = await b.newPage({ viewport: { width: 400, height: 600 }, deviceScaleFactor: 300 / 96 });
  for (const [q, suffix] of [['?trim', ''], ['?guides', '-guides']]) {
    await pv.goto(url + q, { waitUntil: 'networkidle' }); await pv.evaluate(() => document.fonts.ready);
    const sheets = await pv.$$('.sheet.two');
    await sheets[0].screenshot({ path: path.join(__dirname, `front${suffix}.png`) });
    await sheets[1].screenshot({ path: path.join(__dirname, `back${suffix}.png`) });
    await pv.goto(url + q + '&single', { waitUntil: 'networkidle' }); await pv.evaluate(() => document.fonts.ready);
    await (await pv.$('.sheet.one')).screenshot({ path: path.join(__dirname, `single${suffix}.png`) });
    await pv.goto(url + q + '&all', { waitUntil: 'networkidle' }); await pv.evaluate(() => document.fonts.ready);
    await (await pv.$('.sheet.all')).screenshot({ path: path.join(__dirname, `single-all${suffix}.png`) });
  }
  await b.close();
})();
