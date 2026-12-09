"""Builds the 3x5 handout card (front + back) from the Christmas page.
Run:  python3 build.py && node render.js
Output: adore-him-card-print.pdf (with 1/8" bleed, for a print shop),
        adore-him-card-3x5.pdf (exact 3x5 trim, no bleed),
        front.png / back.png previews."""
import re, random, pathlib
here = pathlib.Path(__file__).parent
site = (here.parent / 'christmas' / 'index.html').read_text()

# the hero manger, exactly as on the site
m = re.search(r'(<svg viewBox="0 0 440 250">.*?</svg>)', site, re.S)
manger = m.group(1)
straw_js = re.search(r'(\(function straw\(\) \{.*?\n  \}\)\(\);)', site, re.S).group(1)

# QR: same code as the site's, in ink on cream with its own quiet zone
qr = (here.parent / 'christmas-qr' / 'adore-him-qr.svg').read_text()
qr = re.sub(r'<rect[^>]*fill="white"[^>]*/>', '', qr)
qr = qr.replace('fill="black"', 'fill="#2e1f13"').replace('<svg ', '<svg class="qr" ', 1)

# string lights draped across the top (static version of the site's canvas)
def lights(w=312, h=70):
    rnd = random.Random(11)
    out = []
    swags = [(-10, w / 2, -4, 34, 1), (w / 2, w + 10, -4, 34, 1), (-10, w + 10, 1, 18, .6)]
    for x0, x1, y0, sag, d in swags:
        pts = ' '.join(f'{x0 + (x1 - x0) * i / 40:.1f},{y0 + sag * 4 * (i / 40) * (1 - i / 40):.1f}' for i in range(41))
        out.append(f'<polyline points="{pts}" fill="none" stroke="rgba(74,48,25,{.55 * d})" stroke-width=".7"/>')
    for x0, x1, y0, sag, d in swags:
        n = int((x1 - x0) / (17 / d))
        for i in range(1, n):
            t = i / n; x = x0 + (x1 - x0) * t; y = y0 + sag * 4 * t * (1 - t) + 3 * d
            a = (.55 + .45 * rnd.random()) * d
            r = 1.5 * d + .35
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 6:.1f}" fill="url(#bulb)" opacity="{a:.2f}"/>')
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="#fff8e4" stroke="rgba(200,120,40,{.5 * d:.2f})" stroke-width=".5"/>')
    return (f'<svg class="lights" viewBox="0 0 {w} {h}"><defs><radialGradient id="bulb">'
            '<stop offset="0" stop-color="#ffb450" stop-opacity=".65"/><stop offset="1" stop-color="#ffb450" stop-opacity="0"/>'
            '</radialGradient></defs>' + ''.join(out) + '</svg>')

# the single-sided card needs its own copy of the art, with its own ids
def suffixed(svg, sfx):
    for i in re.findall(r'id="([^"]+)"', svg):
        svg = svg.replace(f'id="{i}"', f'id="{i}{sfx}"').replace(f'url(#{i})', f'url(#{i}{sfx})')
    return svg
straw_js = (straw_js.replace('(function straw() {', "['straw', 'straw-s', 'straw-s4'].forEach(function straw(id) {")
                    .replace("document.getElementById('straw');", 'document.getElementById(id); if (!g) return;'))
straw_js = straw_js[:straw_js.rstrip().rfind('})();')] + '});'

html = (here / 'card.template.html').read_text()
html = html.replace('{{MANGER_S}}', suffixed(manger, '-s')).replace('{{QR_S}}', qr).replace('{{LIGHTS_S}}', suffixed(lights(), '-s'))
html = html.replace('{{MANGER_S4}}', suffixed(manger, '-s4')).replace('{{LIGHTS_S4}}', suffixed(lights(), '-s4'))
html = html.replace('{{MANGER}}', manger).replace('{{STRAW_JS}}', straw_js).replace('{{QR}}', qr).replace('{{LIGHTS}}', lights())
(here / 'card.html').write_text(html)
print('wrote card.html')
