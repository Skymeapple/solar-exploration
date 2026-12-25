"""Captions as SVG (rasterised by raster.js)."""
import numpy as np, base64, sys
n = len(np.load("build/dust.npz")["k"])//1000*1000
f = base64.b64encode(open("build/font/package/files/young-serif-latin-400-normal.woff2","rb").read()).decode()
st = f"<style>@font-face{{font-family:Y;src:url(data:font/woff2;base64,{f})}}text{{font-family:Y;fill:#fff3e0;text-anchor:middle}}</style>"
halo = '<defs><filter id="h" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur stdDeviation="26"/></filter></defs>'
def cap(rows):
    t = "".join(f'<text x="960" y="{y}" font-size="{s}">{x}</text>' for x, y, s in rows)
    b = t.replace("<text", '<text style="fill:#050608;stroke:#050608;stroke-width:26" filter="url(#h)"')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">{st}{halo}{b}{b}{t}</svg>'
for i, r in enumerate([[(f"One star. {n:,} grains of dust.", 985, 50)], [("No steering. Only gravity.", 985, 50)],
    [("Three Lives of the Same Dust", 545, 104), ("Every grain was pushed once. Gravity did the rest.", 640, 44)]]):
    open(f"build/text{i}.svg", "w").write(cap(r))
