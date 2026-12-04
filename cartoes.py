"""Cartões animados do perfil, em pontinhos. Rodar: python3 cartoes.py [SAIDA] [--teste]"""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from fontTools.ttLib import TTCollection
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = next((a for a in sys.argv[1:] if not a.startswith("-")), f"{AQUI}/assets"); TESTE = "--teste" in sys.argv
os.makedirs(SAIDA, exist_ok=True)
E, CEL, FPS, DUR = 2, 4, 15, 8                       # escala de tela, tamanho do ponto, quadros por segundo, ciclo
N = FPS * DUR; VAO = 6 * E; RAIO = 18 * E
FUNDO = (6, 7, 12); PALETA = np.array([FUNDO, (19, 22, 170), (44, 48, 255), (214, 216, 255)], np.uint8)
HN = "/System/Library/Fonts/HelveticaNeue.ttc"; MONO = "/System/Library/Fonts/SFNSMono.ttf"
def fonte(tam, peso="bold"): return ImageFont.truetype(MONO, tam * E) if peso == "mono" else ImageFont.truetype(HN, tam * E, index={"bold": 1, "medium": 10, "roman": 0}[peso])
B = np.array([[0]])
for _ in range(3): B = np.block([[4 * B, 4 * B + 2], [4 * B + 3, 4 * B + 1]])
BAYER = (B + .5) / 64

def espacado(d, x, y, s, f, cor, esp, meio=False):
    larg = sum(d.textlength(c, f) + esp for c in s) - esp
    if meio: x -= larg / 2
    for c in s: d.text((x, y), c, cor, f, anchor="lm"); x += d.textlength(c, f) + esp
    return larg
def grade(w, h): return np.meshgrid(np.arange(w) / h, np.arange(h) / h)
def fluido(w, h, a, fase=0.):
    """Campo que escorre e fecha o ciclo: o tempo só entra por seno e cosseno."""
    x, y = grade(w, h); c, s = math.cos(a), math.sin(a)
    u = x * 1.5 + .55 * np.sin(2.3 * y + 1.1 * c + fase) + .25 * np.sin(3.7 * x - 1.3 * s)
    v = y * 1.7 + .5 * np.sin(1.9 * x + 1.2 * s + fase * 1.7)
    f = np.sin(2.6 * u + 1.5 * np.sin(2.1 * v + .9 * c) + .8 * s)
    return np.clip(.5 + .5 * f, 0, 1) ** 1.6
def pontos(f, forca=1.):
    """0..1 vira 4 tons por trama ordenada, um ponto por célula."""
    h, w = f.shape; b = np.tile(BAYER, (h // 8 + 1, w // 8 + 1))[:h, :w]
    n = np.clip(np.floor(np.clip(f * forca, 0, 1) * 3 + b), 0, 3).astype(int)
    return Image.fromarray(PALETA[n]).resize((w * CEL, h * CEL), Image.NEAREST)
def cartao(im, vao=(0, 0, 0, 0)):
    """Canto arredondado, borda fina e respiro transparente em volta (esq, cima, dir, baixo)."""
    w, h = im.size; m = Image.new("L", (w * 2, h * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), RAIO * 2, fill=255)
    o = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0)); ImageDraw.Draw(o).rounded_rectangle((1, 1, w * 2 - 2, h * 2 - 2), RAIO * 2, outline=(255, 255, 255, 34), width=E * 2)
    im = Image.alpha_composite(im.convert("RGBA"), o.resize((w, h), Image.LANCZOS)); im.putalpha(m.resize((w, h), Image.LANCZOS))
    t = Image.new("RGBA", (w + vao[0] + vao[2], h + vao[1] + vao[3]), (0, 0, 0, 0)); t.paste(im, (vao[0], vao[1])); return t
def grava(nome, quadros, fps=FPS, ext="webp", **k):
    if TESTE: quadros[0].save(f"{SAIDA}/{nome}.png"); return
    dur = [round((i + 1) * 1000 / fps) - round(i * 1000 / fps) for i in range(len(quadros))]
    quadros[0].save(f"{SAIDA}/{nome}.{ext}", save_all=True, append_images=quadros[1:], duration=dur, loop=0, **(k or dict(lossless=True, quality=60, method=4)))
    print(nome, quadros[0].size, len(quadros), round(os.path.getsize(f"{SAIDA}/{nome}.{ext}") / 1e6, 2), "MB")
IDX = [30] if TESTE else range(N)

# ---- nome
def nome():
    w, h = 846 * E, 340 * E; q = []
    x, y = grade(w // CEL + 1, h // CEL); r = np.hypot((x - x.mean()) / 1.05, (y - .5) / .52); borda = np.clip((r - .42) / .75, 0, 1) ** 1.2
    for i in IDX:
        im = pontos(fluido(w // CEL + 1, h // CEL, 2 * math.pi * i / N) * borda, .95).crop((0, 0, w, h)); d = ImageDraw.Draw(im)
        d.text((w / 2, h / 2 - 12 * E), "dsxiis", (255, 255, 255), fonte(118), anchor="mm")
        espacado(d, w / 2, h / 2 + 72 * E, "VIDEO · MOTION · AI", fonte(15, "medium"), (186, 188, 214), 5 * E, True)
        q.append(cartao(im, (0, 0, 0, VAO // 2)))
    grava("nome", q)

# ---- sobre, com o memoji em pontinhos
OLHOS = [([(128.6, 214.3), (134.3, 206.1), (144.3, 201.1), (155.5, 200.0), (169.3, 204), (178.4, 216.6), (176.4, 222.6), (166.8, 225), (144.3, 225), (133.6, 221.6)], (155.2, 213.4)),
         ([(220.7, 215.3), (228, 206.1), (236, 201.6), (244.3, 200.2), (254, 201.2), (263, 206.1), (270.5, 214.3), (267.4, 222), (255.5, 225), (233, 225), (222.6, 221.6)], (243.2, 213.4))]
def rosto(dx, pisca):
    K = 3; im = Image.open(f"{AQUI}/fonte/foto.jpg").convert("RGB"); cheio = im.copy()
    for c in [(0, 0), (399, 0), (0, 399), (399, 399)]: ImageDraw.floodfill(cheio, c, (255, 0, 255), thresh=26)
    m = Image.fromarray(np.where((np.asarray(cheio) == (255, 0, 255)).all(-1), 0, 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).resize((400 * K, 400 * K), Image.LANCZOS)
    im = im.resize((400 * K, 400 * K), Image.LANCZOS)
    for borda, (cx, cy) in OLHOS:
        o = Image.new("RGB", im.size, (226, 180, 142) if pisca else (250, 250, 250)); d = ImageDraw.Draw(o); p = Image.new("L", im.size, 0)
        if pisca: d.rectangle((0, (cy + 8) * K, 400 * K, (cy + 12) * K), fill=(20, 12, 10))
        else:
            for raio, cor in ((15.4, (74, 44, 26)), (9.3, (7, 5, 5))): d.ellipse([(cx + dx - raio) * K, (cy - raio) * K, (cx + dx + raio) * K, (cy + raio) * K], fill=cor)
            d.ellipse([(cx + dx - 8.3) * K, (cy - 9.7) * K, (cx + dx - 1.7) * K, (cy - 3) * K], fill=(255, 255, 255))
        ImageDraw.Draw(p).polygon([(a * K, b * K) for a, b in borda], fill=255); im.paste(o, (0, 0), p)
    g = np.asarray(im.convert("L").crop((70 * K, 45 * K, 330 * K, 345 * K)), np.float32) / 255; a = np.asarray(m.crop((70 * K, 45 * K, 330 * K, 345 * K)), np.float32) / 255
    return g, a
def tons(g): g = np.clip((g - .05) * 1.2, 0, 1); return np.where(g < .28, g * 1.25, g ** 1.12)
def foto(n=154, al=130):
    """Foto de perfil do GitHub: o dobro de 460 px, para reduzir sem borrar os pontos."""
    la = round(al * 260 / 300); g, m = [np.asarray(Image.fromarray(v).resize((la, al), Image.BOX)) for v in rosto(0, False)]
    x0, y0 = (n - la) // 2, (n - al) // 2; M = np.zeros((n, n), np.float32); M[y0:y0 + al, x0:x0 + la] = m
    perto = np.asarray(Image.fromarray((M * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(n / 18)), np.float32) / 255
    f = fluido(n, n, 2.2, 2.) * np.clip(1 - perto * 1.5, 0, 1) * .85
    f[y0:y0 + al, x0:x0 + la] = np.where(m > .5, tons(g), f[y0:y0 + al, x0:x0 + la])
    pontos(f).resize((n * 6, n * 6), Image.NEAREST).crop((0, 0, 920, 920)).save(f"{AQUI}/fonte/foto-pontos.png")
FRASES = ["video editing", "motion design", "AI-powered creativity"]
def sobre():
    w, h = 564 * E - VAO, 282 * E - VAO; cw, ch = w // CEL + 1, h // CEL + 1; q = []; memo = {}
    for i in IDX:
        t = i / FPS; a = 2 * math.pi * i / N; dx = round(5 * math.sin(a) * 2) / 2; pisca = any(b <= t < b + .14 for b in (2.6, 6.2))
        if (dx, pisca) not in memo:
            g, m = rosto(dx, pisca); al = int(ch * .97); la = int(al * 260 / 300)
            memo[dx, pisca] = [np.asarray(Image.fromarray(v).resize((la, al), Image.BOX)) for v in (g, m)]
        g, m = memo[dx, pisca]; al, la = g.shape
        x, _ = grade(cw, ch); f = fluido(cw, ch, a, 2.) * np.clip((x / x.max() - .42) / .6, 0, 1) * .3
        x0, y0 = cw - la - 7, ch - al; g2 = tons(g)
        f[y0:y0 + al, x0:x0 + la] = np.where(m > .5, g2, f[y0:y0 + al, x0:x0 + la])
        im = pontos(f).crop((0, 0, w, h)); d = ImageDraw.Draw(im); X = 28 * E
        espacado(d, X, 46 * E, "ABOUT", fonte(13, "medium"), (140, 143, 175), 4 * E)
        for k, l in enumerate(("I make videos,", "motion and apps.")): d.text((X, (104 + 40 * k) * E), l, (255, 255, 255), fonte(32), anchor="lm")
        k = int(t / DUR * 3); s = t - k * DUR / 3; fr = FRASES[k]; n = int(min(len(fr), max(0, (s - .15) * 18)))
        if s > DUR / 3 - .4: n = int(len(fr) * max(0, (DUR / 3 - s) / .4))
        tx = "> " + fr[:n]; f_ = fonte(16, "mono"); d.text((X, 214 * E), tx, (186, 188, 214), f_, anchor="lm")
        if n < len(fr) or int(t * 3) % 2 == 0: c = X + d.textlength(tx, f_) + 2 * E; d.rectangle((c, 205 * E, c + 8 * E, 223 * E), fill=(44, 48, 255))
        q.append(cartao(im, (0, VAO // 2, VAO, VAO // 2)))
    grava("sobre", q)

# ---- trabalhos: um corte de cada
D, A, Z, L, C, T = "2061812579496788033", "2062186543637496303", "2062293246630330745", "2061944951865319776", "2064482925123649980", "2063960126382354543"
CORTES = [(D, 11.6, 1.6), (A, 1.8, 1.4), (T, 0.4, 1.7), (L, 1.6, 1.6), (C, 7.0, 1.6), (Z, 3.4, 1.7), (D, 23.2, 1.2)]
PW, PH, PD = 1.0, 2.07, .115                          # celular: largura, altura, espessura
def aparelho(k=600):
    """Frente do celular em cinza e o recorte da tela."""
    w, h = k, int(k * PH); g = Image.new("L", (w, h), 0); d = ImageDraw.Draw(g); r = int(.165 * k)
    for i in range(int(.028 * k)): d.rounded_rectangle((i, i, w - 1 - i, h - 1 - i), r - i, outline=int(235 - 90 * i / (.028 * k)), width=2)
    t = Image.new("L", (w, h), 0); m = int(.052 * k); ImageDraw.Draw(t).rounded_rectangle((m, m, w - 1 - m, h - 1 - m), r - m, fill=255)
    ImageDraw.Draw(t).rounded_rectangle((w / 2 - .13 * k, .085 * k, w / 2 + .13 * k, .16 * k), .04 * k, fill=0)
    c = Image.new("L", (w, h), 0); ImageDraw.Draw(c).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
    return [np.asarray(v) for v in (g, t, c)]
def projeta(z, ry, rx, rz, alt, cx, cy):
    P = np.array([(-PW / 2, -PH / 2, z), (PW / 2, -PH / 2, z), (PW / 2, PH / 2, z), (-PW / 2, PH / 2, z)])
    c, s = math.cos(ry), math.sin(ry); P = P @ np.array([(c, 0, -s), (0, 1, 0), (s, 0, c)])
    c, s = math.cos(rx), math.sin(rx); P = P @ np.array([(1, 0, 0), (0, c, s), (0, -s, c)])
    c, s = math.cos(rz), math.sin(rz); P = P @ np.array([(c, s, 0), (-s, c, 0), (0, 0, 1)])
    e = alt / PH * 6 / (6 - P[:, 2]); return np.stack([cx + P[:, 0] * e, cy + P[:, 1] * e], 1).astype(np.float32)
def tela_pontos(v, masc, luz):
    """Pontos por cima do vídeo: a cor de base não muda, e onde há letra ou contorno o vídeo fica inteiro."""
    import cv2
    gh, gw = luz.shape; h, w = gh * CEL, gw * CEL; v = v[:h, :w] / 255; p = cv2.resize(v, (gw, gh), interpolation=cv2.INTER_AREA)
    b = np.tile(BAYER, (gh // 8 + 1, gw // 8 + 1))[:gh, :gw]; claro = p.max(-1, keepdims=True) > .45
    o = np.where((b < .1 + .34 * luz)[..., None], np.where(claro, p * .76, p * 1.5 + .045), p)
    c = v.reshape(gh, CEL, gw, CEL, 3); d = cv2.dilate(((c.max((1, 3)) - c.min((1, 3))).max(-1) > .16).astype(np.uint8), np.ones((2, 2), np.uint8))
    t = cv2.resize(masc[:h, :w], (gw, gh), interpolation=cv2.INTER_AREA); d[t < .98] = 0
    up = lambda a: np.repeat(np.repeat(a, CEL, 0), CEL, 1)
    return np.where(up(d)[..., None] > 0, v, up(o)).clip(0, 1) * 255, up(t > .5)[..., None]
def trabalhos(alt=512, cy=.5):
    import cv2
    w, h = 282 * E, 282 * E - VAO; fps = 24; vs = []; K = 600; fr, tela, cont = aparelho(K); th, tw = fr.shape
    for ident, ini, dur in CORTES:
        b = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ini), "-t", str(dur), "-i", f"{AQUI}/fonte/videos/hd_{ident}.mp4", "-vf", f"fps={fps},scale=556:988:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
        v = np.frombuffer(b, np.uint8).reshape(-1, 988, 556, 3); py, px = th - 988, tw - 556   # vídeo inteiro na largura; em cima e embaixo, estica a borda
        vs += [np.pad(f_, ((py // 2, py - py // 2), (px // 2, px - px // 2), (0, 0)), "edge") for f_ in v]
    n = len(vs); q = []; src = np.array([(0, 0), (tw, 0), (tw, th), (0, th)], np.float32); gx, gy = w // CEL, h // CEL
    for i in ([24 * 4] if TESTE else range(n)):
        a = 2 * math.pi * (i // 3 * 3) / n; pose = (-.34 + .13 * math.sin(a), .10 + .04 * math.cos(a), .06 + .015 * math.sin(a), alt, w / 2, h * cy + 5 * math.sin(2 * a))
        corpo = np.zeros((h, w), np.float32); solido = np.zeros((h, w), np.float32)
        for k in range(15):                            # lateral: camadas de trás para a frente
            M = cv2.getPerspectiveTransform(src, projeta(-PD / 2 + PD * k / 14, *pose)); c = cv2.warpPerspective(cont, M, (w, h), flags=cv2.INTER_AREA) / 255.
            corpo = corpo * (1 - c) + c * (.30 + .30 * abs(math.sin(math.pi * k / 14))); solido = np.maximum(solido, c)
        f = cv2.warpPerspective(fr, M, (w, h), flags=cv2.INTER_AREA) / 255.; corpo = corpo * (1 - c) + f * c
        s_ = cv2.warpPerspective(tela, M, (w, h), flags=cv2.INTER_AREA) / 255.
        x, y = grade(gx, gy); r = np.hypot(x - x.mean(), y - .5); campo = fluido(gx, gy, a, 5.) * np.clip((r - .22) / .5, 0, 1) * .9
        red = lambda v: cv2.resize(v, (gx, gy), interpolation=cv2.INTER_AREA)
        campo = campo * (1 - red(solido)) + red(corpo.astype(np.float32))
        im = np.asarray(pontos(campo)).astype(np.float32); v = cv2.warpPerspective(vs[i], M, (w, h), flags=cv2.INTER_AREA).astype(np.float32)
        v, t = tela_pontos(v, s_, fluido(gx, gy, a, 1.))
        q.append(cartao(Image.fromarray(np.where(t, v, im[:gy * CEL, :gx * CEL]).astype(np.uint8)), (0, VAO // 2, 0, VAO // 2)))
    grava("trabalhos", q, fps, "avif", quality=74, speed=5)

# ---- ferramentas
FERRAMENTAS = ["Premiere Pro", "After Effects", "Blender", "Remotion", "Three.js", "Claude"]
def ferramentas():
    w, h = 846 * E, 150 * E; q = []; f_ = fonte(16, "medium"); x, y = grade(w // CEL + 1, h // CEL + 1)
    lados = np.clip((np.abs(x / x.max() - .5) * 2 - .62) / .5, 0, 1)
    for i in IDX:
        im = pontos(fluido(w // CEL + 1, h // CEL + 1, 2 * math.pi * i / N, 4.) * lados, .9).crop((0, 0, w, h)).convert("RGBA"); d = ImageDraw.Draw(im)
        espacado(d, w / 2, 40 * E, "STACK", fonte(13, "medium"), (140, 143, 175), 4 * E, True)
        ls = [d.textlength(s, f_) + 32 * E for s in FERRAMENTAS]; X = (w - sum(ls) - 10 * E * (len(ls) - 1)) / 2; y0 = 70 * E
        for s, l in zip(FERRAMENTAS, ls):
            d.rounded_rectangle((X, y0, X + l, y0 + 40 * E), 20 * E, fill=(20, 22, 34), outline=(58, 61, 88), width=E)
            d.text((X + l / 2, y0 + 20 * E), s, (226, 228, 246), f_, anchor="mm"); X += l + 10 * E
        q.append(cartao(im, (0, VAO // 2, 0, VAO // 2)))
    grava("ferramentas", q)

# ---- botões
FONTES = TTCollection(HN).fonts
def contorno(s, tam, x, y):
    f = FONTES[10]; gl, mapa, e = f.getGlyphSet(), f.getBestCmap(), tam / f["head"].unitsPerEm; pen = SVGPathPen(gl, ntos=lambda v: f"{v:.1f}")
    for ch in s: g = mapa[ord(ch)]; gl[g].draw(TransformPen(pen, (e, 0, 0, -e, x, y))); x += gl[g].width * e
    return pen.getCommands(), x
ICONE_X = "M18.901 1.153h3.68l-8.04 9.19L24 22.846h-7.406l-5.8-7.584-6.638 7.584H.474l8.6-9.83L0 1.154h7.594l5.243 6.932ZM17.61 20.644h2.039L6.486 3.24H4.298Z"
def botao(arq, txt, icone):
    p, fim = contorno(txt, 16, 47, 27.6); w = fim + 22
    open(f"{SAIDA}/{arq}.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="44" viewBox="0 0 {w:.0f} 44"><rect x="1" y="1" width="{w-2:.0f}" height="42" rx="21" fill="#06070C" stroke="#3A3D58" stroke-width="1.5"/><g fill="#fff">{icone}<path d="{p}"/></g></svg>')
def botoes():
    botao("botao-x", "X / Twitter", f'<path transform="translate(21 14.5) scale(.64)" d="{ICONE_X}"/>')
    botao("botao-cortina", "Cortina", '<path d="M29.5 15.5 23 22l6.5 6.5" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>')

if __name__ == "__main__":
    for f in (foto, nome, sobre, trabalhos, ferramentas, botoes): f()
