"""Vira trechos dos vídeos do X em quadros animados. Rodar: python3 videos.py PASTA_DOS_VIDEOS"""
import subprocess, sys
from PIL import Image, ImageDraw
LADO, FPS = 420, 18
VAO = 6  # respiro transparente em volta, para os vídeos se encostarem sem quebrar a linha
TRECHOS = [("2061944951865319776", 0, 8, "dono-logo"), ("2062186543637496303", 0, 6, "aquapulse"), ("2062293246630330745", 0, 6.9, "zela360"),
           ("2061812579496788033", 11, 6.8, "dono-film"), ("2064482925123649980", 8, 7, "create"), ("2063960126382354543", 0, 7, "tento")]
m = Image.new("L", (LADO * 2, LADO * 2), 0)
ImageDraw.Draw(m).rounded_rectangle((0, 0, LADO * 2 - 1, LADO * 2 - 1), 56, fill=255)
m = m.resize((LADO, LADO), Image.LANCZOS)
for ident, ini, dur, nome in TRECHOS:
    bruto = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ini), "-t", str(dur), "-i", f"{sys.argv[1]}/hd_{ident}.mp4", "-vf",
                            f"crop=iw:iw,fps={FPS},scale={LADO}:{LADO}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    n = LADO * LADO * 3
    q = [Image.frombytes("RGB", (LADO, LADO), bruto[i:i + n]) for i in range(0, len(bruto), n)]
    for i, f in enumerate(q):
        f.putalpha(m)
        q[i] = Image.new("RGBA", (LADO + 2 * VAO, LADO + 2 * VAO), (0, 0, 0, 0))
        q[i].paste(f, (VAO, VAO))
    if nome in ("dono-logo", "aquapulse", "zela360"):  # começa no logo pronto, não na tela vazia
        q = q[-FPS:] + q[:-FPS]
    q[0].save(f"assets/{nome}.webp", save_all=True, append_images=q[1:], duration=1000 // FPS, loop=0, quality=62, method=4)
