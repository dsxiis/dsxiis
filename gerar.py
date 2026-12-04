"""Gera as artes animadas do perfil em assets/. Rodar: python3 gerar.py"""
import base64, io, math, random
from fontTools.ttLib import TTCollection
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from PIL import Image, ImageDraw, ImageFilter

FUNDO, AZUL, TINTA = "#FAF9F5", "#1316E1", "#1B1B1B"
T = 9  # segundos de uma volta da agulha
FONTES = TTCollection("/System/Library/Fonts/HelveticaNeue.ttc").fonts
BOLD, ROMAN, MEDIUM = FONTES[1], FONTES[0], FONTES[10]


def texto(s, fonte, tam, x, y, cor, aperto=-0.03):
    """Texto virado em contorno: o GitHub não carrega fonte dentro de SVG. Devolve (svg, largura)."""
    glifos, mapa, esc = fonte.getGlyphSet(), fonte.getBestCmap(), tam / fonte["head"].unitsPerEm
    pen, cx = SVGPathPen(glifos, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip(".")), x
    for ch in s:
        g = mapa[ord(ch)]
        glifos[g].draw(TransformPen(pen, (esc, 0, 0, -esc, cx, y)))
        cx += glifos[g].width * esc + aperto * tam
    return f'<path fill="{cor}" d="{pen.getCommands()}"/>', cx - x - aperto * tam


def curva(pts):
    """Curva fechada e suave passando pelos pontos."""
    n, d = len(pts), f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f"C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}"
    return d + "Z"


def rosto():
    """O memoji sem o fundo, em PNG."""
    im = Image.open("fonte/foto.jpg").convert("RGB")
    cheio = im.copy()
    for canto in [(0, 0), (399, 0), (0, 399), (399, 399)]:
        ImageDraw.floodfill(cheio, canto, (255, 0, 255), thresh=26)
    m = Image.new("L", im.size, 255)
    m.putdata([0 if p == (255, 0, 255) else 255 for p in cheio.get_flattened_data()])
    m = m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    im.putalpha(m)
    b = io.BytesIO()
    im.crop((70, 45, 330, 345)).save(b, "PNG", optimize=True)
    return base64.b64encode(b.getvalue()).decode()


# Contorno de cada olho e centro da íris, medidos na foto de 400 px.
OLHOS = [
    ([(128.6, 214.3), (134.3, 206.1), (144.3, 201.1), (155.5, 200.0), (169.3, 204), (178.4, 216.6), (176.4, 222.6), (166.8, 225), (144.3, 225), (133.6, 221.6)], (155.2, 213.4)),
    ([(220.7, 215.3), (228, 206.1), (236, 201.6), (244.3, 200.2), (254, 201.2), (263, 206.1), (270.5, 214.3), (267.4, 222), (255.5, 225), (233, 225), (222.6, 221.6)], (243.2, 213.4)),
]


def olhos():
    s = ""
    for i, (borda, (cx, cy)) in enumerate(OLHOS):
        mx, my = sum(p[0] for p in borda) / len(borda), sum(p[1] for p in borda) / len(borda)
        folga = [(mx + (x - mx) * 1.07, my + (y - my) * 1.2 - 1.2) for x, y in borda]
        s += f'''<clipPath id="o{i}"><path d="{curva(borda)}"/></clipPath><clipPath id="p{i}"><path d="{curva(folga)}"/></clipPath>
<g clip-path="url(#o{i})"><rect x="{cx-40}" y="190" width="80" height="45" fill="url(#branco)"/>
<g class="olhar"><circle cx="{cx}" cy="{cy}" r="15.4" fill="url(#iris)"/><circle cx="{cx}" cy="{cy}" r="9.3" fill="#070505"/><circle cx="{cx-5}" cy="{cy-6.4}" r="3.3" fill="#F4F4F4"/></g></g>
<g clip-path="url(#p{i})"><g class="pisca"><rect x="{cx-40}" y="160" width="80" height="36" fill="#E2B48E"/><rect x="{cx-40}" y="194" width="80" height="2.6" fill="#1d1210"/></g></g>'''
    return s


def capa():
    L, A = 1280, 560
    tx = 520
    t1, w1 = texto("Video Editor.", BOLD, 122, tx, 178, AZUL, -0.035)
    t2, w2 = texto("Motion Design / AI", ROMAN, 66, tx + 2, 254, AZUL, -0.03)
    t3, w3 = texto("3P", BOLD, 34, tx + 14, 336, TINTA, -0.02)
    t4, w4 = texto("Creative Director", MEDIUM, 27, tx + 84, 321, TINTA, -0.02)
    t5, _ = texto("3P Marketing", MEDIUM, 27, tx + 84, 352, TINTA, -0.02)
    caixas = [(tx - 6, 78, w1 + 14, 112), (tx - 6, 196, w2 + 14, 78), (tx - 10, 286, w4 + 106, 84)]

    ini, fim = 56, L - 56
    larg = fim - ini
    terco = larg / 3
    css, sel, clipes = "", "", ""
    for i, (x, y, w, h) in enumerate(caixas):
        a, b = i / 3 * 100, (i + 1) / 3 * 100
        vis = f"0%,{max(a-0.01,0):.2f}%{{opacity:0}}{a+1.6:.2f}%,{b-1.6:.2f}%{{opacity:1}}{min(b,100):.2f}%,100%{{opacity:0}}"
        css += f"@keyframes s{i}{{{vis}}}.s{i}{{opacity:0;animation:s{i} {T}s linear infinite}}"
        pega = "".join(f'<rect x="{px-5:.1f}" y="{py-5:.1f}" width="10" height="10" fill="{FUNDO}" stroke="{AZUL}" stroke-width="2"/>'
                       for px in (x, x + w / 2, x + w) for py in (y, y + h / 2, y + h) if (px, py) != (x + w / 2, y + h / 2))
        sel += f'<g class="s{i}"><rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" fill="none" stroke="{AZUL}" stroke-width="2"/>{pega}</g>'
        cx, cy, cw = ini + i * terco, 418 + i * 26, terco
        clipes += f'<rect x="{cx:.1f}" y="{cy}" width="{cw:.1f}" height="20" rx="5" fill="{AZUL}" opacity=".16"/><rect class="s{i}" x="{cx:.1f}" y="{cy}" width="{cw:.1f}" height="20" rx="5" fill="{AZUL}"/>'

    random.seed(3)
    onda = ""
    for k in range(int(larg // 9)):
        u = k / (larg // 9)
        h = 4 + 24 * abs(math.sin(u * 21) * math.sin(u * 5.3 + 1)) * (0.55 + 0.45 * random.random())
        onda += f"M{ini+4+k*9} {515-h/2:.1f}v{h:.1f}"
    regua = "".join(f"M{ini+k*larg/36:.1f} 400v{-10 if k % 6 == 0 else -5}" for k in range(37))

    css += f'''@keyframes agulha{{from{{transform:translateX(0)}}to{{transform:translateX({larg}px)}}}}
.agulha{{animation:agulha {T}s linear infinite}}
@keyframes olhar{{0%{{transform:translate(7px,1.5px)}}4%{{transform:translate(-7px,2.5px)}}100%{{transform:translate(7px,2px)}}}}
.olhar{{animation:olhar {T}s ease-in-out infinite}}
@keyframes pisca{{0%,46%,48.6%,79%,81.6%,100%{{transform:translateY(0)}}47%,47.8%,80%,80.8%{{transform:translateY(31px)}}}}
.pisca{{animation:pisca {T}s linear infinite}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.s0{{opacity:1}}}}'''

    # O memoji ocupa 260x300 px da foto, a partir de (70,45).
    esc = 1.17
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {L} {A}" role="img" aria-label="dsxiis. Video Editor. Motion Design / AI. Creative Director, 3P Marketing.">
<style>{css}</style>
<defs><radialGradient id="iris" cx=".5" cy=".62" r=".6"><stop offset=".45" stop-color="#5b3a2a"/><stop offset="1" stop-color="#1f120d"/></radialGradient>
<linearGradient id="branco" x1="0" y1="0" x2="0" y2="1"><stop offset=".2" stop-color="#cfd4d8"/><stop offset=".6" stop-color="#f1f3f4"/></linearGradient>
<clipPath id="ate"><rect class="agulha" x="{ini-larg}" y="490" width="{larg}" height="50"/></clipPath></defs>
<rect width="{L}" height="{A}" rx="28" fill="{FUNDO}"/>
<g transform="translate(128 24) scale({esc}) translate(-70 -45)"><image x="70" y="45" width="260" height="300" href="data:image/png;base64,{rosto()}"/>{olhos()}</g>
{t1}{t2}<rect x="{tx+2}" y="294" width="60" height="60" rx="11" fill="none" stroke="{TINTA}" stroke-width="3"/>{t3}{t4}{t5}{sel}
<path d="{regua}" stroke="{TINTA}" stroke-width="2" opacity=".28"/>{clipes}
<path d="{onda}" stroke="{AZUL}" stroke-width="4" stroke-linecap="round" opacity=".2"/><path d="{onda}" stroke="{AZUL}" stroke-width="4" stroke-linecap="round" clip-path="url(#ate)"/>
<g class="agulha"><path d="M{ini-9} 384h18v13l-9 10l-9 -10z" fill="{TINTA}"/><path d="M{ini} 400V536" stroke="{TINTA}" stroke-width="3"/></g>
</svg>'''


def cortina():
    """Cartão da Cortina: uma barra de menu que esconde e mostra os ícones sozinha."""
    L, A, V, y = 1280, 300, 6, 150
    nome, _ = texto("Cortina", BOLD, 92, 56, 132, AZUL, -0.035)
    l1, _ = texto("Hides menu bar icons", ROMAN, 38, 60, 196, TINTA, -0.025)
    l2, _ = texto("on macOS 27. Open source.", ROMAN, 38, 60, 242, TINTA, -0.025)
    hora, _ = texto("09:41", MEDIUM, 30, 1128, 161, "#fff", 0)
    traco = 'fill="none" stroke="#fff" stroke-linecap="round" stroke-linejoin="round"'
    icones = [f'<path d="M600 {y+12}l13 -24l13 24z" {traco} stroke-width="5"/>',
              f'<circle cx="670" cy="{y}" r="12" {traco} stroke-width="5"/><circle cx="670" cy="{y}" r="4"/>',
              f'<rect x="715" y="{y-12}" width="24" height="24" rx="7"/>',
              f'<path d="M776 {y+11}v-9M786 {y+11}v-22M796 {y+11}v-15" {traco} stroke-width="5"/>']
    css = grupo = ""
    for i, ic in enumerate(icones):
        a, b = 42 + i * 1.5, 94 + (3 - i) * 1.5
        css += (f"@keyframes i{i}{{0%,{a}%{{opacity:1;transform:none}}{a+5}%,{b-5}%{{opacity:0;transform:translateX(26px)}}"
                f"{b}%,100%{{opacity:1;transform:none}}}}.i{i}{{animation:i{i} {V}s ease-in-out infinite}}")
        grupo += f'<g class="i{i}">{ic}</g>'
    css += (f"@keyframes gira{{0%,41%{{transform:scaleX(1)}}45%,88%{{transform:scaleX(-1)}}92%,100%{{transform:scaleX(1)}}}}"
            f".gira{{transform-origin:862px {y}px;animation:gira {V}s ease-in-out infinite}}"
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")
    sistema = (f'<path d="M918 {y-4}a26 26 0 0 1 36 0M926 {y+4}a15 15 0 0 1 20 0" {traco} stroke-width="5"/><circle cx="936" cy="{y+12}" r="3.6"/>'
               f'<rect x="990" y="{y-11}" width="42" height="22" rx="7" {traco} stroke-width="3"/><rect x="995" y="{y-6}" width="26" height="12" rx="3"/>'
               f'<path d="M1037 {y-3}v6" {traco} stroke-width="4"/>'
               f'<rect x="1066" y="{y-13}" width="32" height="11" rx="5.5" {traco} stroke-width="3"/><rect x="1065" y="{y+2}" width="34" height="12" rx="6"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {L} {A}" role="img" aria-label="Cortina. Hides menu bar icons on macOS 27. Open source.">
<style>{css}</style><rect width="{L}" height="{A}" rx="28" fill="{FUNDO}"/>{nome}{l1}{l2}
<rect x="556" y="112" width="668" height="76" rx="20" fill="#0B0B0D"/><g fill="#fff">{grupo}{sistema}</g>
<path class="gira" d="M857 {y-11}l11 11l-11 11" {traco} stroke-width="5"/>{hora}</svg>'''


if __name__ == "__main__":
    open("assets/capa.svg", "w").write(capa())
    open("assets/cortina.svg", "w").write(cortina())
