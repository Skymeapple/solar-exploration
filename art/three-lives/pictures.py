"""The three target pictures, drawn as SVG with the same five pigments.

A pixel's hue says which pigment a grain must have; its brightness says how
many grains belong there. Black is empty space. Writes build/{0,1,2}.svg
"""
import math, random, pathlib

CREAM, CORAL, OCHRE, TEAL, BLUE = (255,237,209), (255,82,56), (255,173,51), (38,204,176), (56,107,255)
W, H = 1920, 1080
STAR = [(960, 415), (560, 545), (1150, 330)]      # where the star sits in each picture

def c(col, k=1.0): return "rgb(%d,%d,%d)" % tuple(round(v*k) for v in col)
def path(d, col, k=1, extra=""): return f'<path d="{d}" fill="{c(col,k)}" {extra}/>'
def line(d, col, k=1, w=2): return f'<path d="{d}" fill="none" stroke="{c(col,k)}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def circ(x, y, r, col, k=1): return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{c(col,k)}"/>'

def pappus(x, y, a, s, k):
    """One dandelion seed: stalk plus parasol, pointing along angle a."""
    o, tx, ty = [], x+math.cos(a)*s, y+math.sin(a)*s
    o.append(line(f"M{x:.1f} {y:.1f}L{tx:.1f} {ty:.1f}", CREAM, .75*k, 1.6))
    for i in range(11):
        b = a + (i-5)*.25
        l = s*.52*(1-.035*abs(i-5))
        o.append(line(f"M{tx:.1f} {ty:.1f}Q{tx+math.cos(a)*l*.35:.1f} {ty+math.sin(a)*l*.35:.1f} {tx+math.cos(b)*l:.1f} {ty+math.sin(b)*l:.1f}", CREAM, k, 1.7))
    return "".join(o)

def dandelion():
    r = random.Random(4); x0, y0 = STAR[0]; o = []
    for i in range(260):                                   # meadow
        x = r.uniform(-20, W+20); h = r.uniform(70, 250)*(0.55+0.75*abs(x-960)/960); b = r.uniform(-70, 70)
        o.append(path(f"M{x-6:.0f} 1090Q{x:.0f} {1080-h*.6:.0f} {x+b:.0f} {1080-h:.0f}Q{x+9:.0f} {1080-h*.5:.0f} {x+8:.0f} 1090Z", BLUE, r.uniform(.35,.95)))
    for x, y, s in [(250,800,58),(1660,770,66),(430,905,40),(1480,915,42),(90,925,44),(1845,900,46)]:   # poppies
        o.append(line(f"M{x} {y}Q{x+14} {y+120} {x-6} 1090", TEAL, .8, 5))
        o.append(path(f"M{x-s} {y-s*.35}Q{x-s*.5} {y-s*.95} {x} {y-s*.55}Q{x+s*.5} {y-s*.95} {x+s} {y-s*.35}Q{x+s*.85} {y+s*.6} {x} {y+s*.6}Q{x-s*.85} {y+s*.6} {x-s} {y-s*.35}Z", CORAL, .95))
        o.append(path(f"M{x-s*.55} {y+s*.45}Q{x} {y-s*.45} {x+s*.55} {y+s*.45}Q{x} {y+s*.7} {x-s*.55} {y+s*.45}Z", CORAL, .5))
    for x, y in [(620,900),(1290,880),(1120,985),(790,990),(1730,985),(200,1000)]:      # yellow flowers
        o.append(line(f"M{x} {y}L{x+5} 1090", TEAL, .8, 5))
        for i in range(22):
            a = i*math.tau/22; q = 34 if i%2 else 27
            o.append(line(f"M{x} {y}L{x+math.cos(a)*q:.1f} {y+math.sin(a)*q*.7:.1f}", OCHRE, 1, 5))
    o.append(path(f"M{x0-7} {y0}C{x0-12} {y0+260} {x0+44} {y0+420} {x0+2} 1090L{x0+24} 1090C{x0+64} {y0+420} {x0+10} {y0+260} {x0+7} {y0}Z", TEAL, 1))
    for s in (-1, 1):                                      # toothed leaves
        up, dn = [], []
        for i in range(15):
            t = i/14; x = x0+12+s*(330*t); y = 1075-190*math.sin(t*2.0)-20*t
            w = 46*math.sin(math.pi*min(1,t*.93+.05))*(1.35 if i%2 else .5)
            up.append((x-s*w*.3, y-w)); dn.append((x-s*w*.3, y+w*.8))
        o.append(path("M"+"L".join(f"{a:.0f} {b:.0f}" for a,b in up+dn[::-1])+"Z", TEAL, .8))
        o.append(line("M"+"L".join(f"{(a[0]+b[0])/2:.0f} {(a[1]+b[1])/2:.0f}" for a,b in zip(up,dn)), TEAL, .25, 4))
    n = 190                                                # seed head: a sphere of parasols
    for i in range(n):
        z = 1-2*(i+.5)/n; a = i*2.399963; q = math.sqrt(1-z*z)
        if q < .33: continue
        gap = -1.05 < math.atan2(math.sin(a), math.cos(a)) < -.35 and q > .55
        if gap: continue                                   # the wind has taken these
        o.append(pappus(x0+math.cos(a)*q*42, y0+math.sin(a)*q*42, a, 150*q, .5+.5*q))
    for i in range(80):
        a = i*2.399963; q = 40*math.sqrt(i/80); o.append(circ(x0+math.cos(a)*q, y0+math.sin(a)*q, 3.4, OCHRE, 1))
    for x, y, a, s in [(1225,235,-.6,74),(1370,300,-.25,66),(1395,130,-.7,72),(1560,205,-.35,64),(1690,90,-.6,58),(1740,300,-.2,54),(1850,180,-.5,48)]:
        o.append(pappus(x, y, a, s, 1))
    return "".join(o)

def whale():
    r = random.Random(9); o = []
    for i in range(9):                                     # light falling through water
        x = 180+i*215; o.append(path(f"M{x} -10L{x+70+i%3*30} -10L{x-150+i%2*40} {520+i%4*110}L{x-240} {500+i%4*90}Z", TEAL, .17))
    for y, k in [(26,1),(58,.7),(92,.45)]:                  # surface
        o.append(line("M-20 %d"%y+"".join(f"q40 {-20 if j%2 else 20} 80 0" for j in range(25)), TEAL, k, 7-y/25))
    def coral(x, y, a, l, w, d):
        if d == 0 or l < 7: return
        x2, y2 = x+math.cos(a)*l, y+math.sin(a)*l
        o.append(line(f"M{x:.1f} {y:.1f}L{x2:.1f} {y2:.1f}", CORAL, .95, w))
        for s in (-1, 1): coral(x2, y2, a+s*r.uniform(.25,.55), l*r.uniform(.68,.86), w*.72, d-1)
    for x, l in [(70,72),(215,50),(1740,78),(1870,62),(1590,46),(400,34)]: coral(x, 1085, -math.pi/2+r.uniform(-.1,.1), l, 15*l/70, 6)
    body = ("M322 512C420 415 560 372 730 352C900 332 1040 352 1130 372L1168 330Q1200 342 1196 388"
            "C1330 416 1420 420 1512 384C1540 330 1530 262 1470 206C1560 200 1622 246 1646 306C1690 262 1766 240 1850 262"
            "C1790 312 1730 372 1640 402C1560 470 1420 548 1240 612C1080 668 900 726 720 716C540 706 380 640 330 566Q312 536 322 512Z")
    o.append(f'<defs><clipPath id="b"><path d="{body}"/></clipPath><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c(BLUE,1)}"/><stop offset="1" stop-color="{c(BLUE,.42)}"/></linearGradient></defs>')
    o.append(f'<path d="{body}" fill="url(#g)"/>')
    o.append('<g clip-path="url(#b)">')
    belly = "M322 578C470 598 600 610 740 604C900 598 1060 610 1250 590L1240 760L300 760Z"
    o.append(path(belly, CREAM, .62))
    for i in range(12):                                    # throat grooves
        y = 594+i*11; o.append(line(f"M{318+i*6} {y-8}C{480} {y+14} {640} {y+20} {1010-i*18} {y+6+i*2}", (0,0,0), 1, 4.5))
    o.append(line("M318 560C420 574 500 586 610 604", (0,0,0), 1, 6))
    o.append(line("M322 512C420 415 560 372 730 352C900 332 1040 352 1130 372", TEAL, 1, 16))
    for _ in range(60):
        x = r.uniform(620,1450); y = r.uniform(395,560); o.append(circ(x, y, r.uniform(2,6), BLUE, .12))
    o.append('</g>')
    for i in range(9): o.append(circ(352+i*25, 520-i*13+(i%2)*13, 5.5, CREAM, .9))      # tubercles
    fin = "M770 628C850 610 905 640 930 700C965 790 1010 880 1100 968C1000 950 900 890 842 800C806 744 778 690 770 628Z"
    o.append(f'<path d="{fin}" fill="{c(BLUE,.95)}" stroke="black" stroke-width="9"/>')
    o.append(line("M800 690C840 790 930 900 1070 955", CREAM, .95, 9))
    o.append(f'<circle cx="{STAR[1][0]}" cy="{STAR[1][1]}" r="24" fill="black"/>')
    for i in range(74):                                    # a turning shoal
        t = r.random(); a = 2.6+t*2.7; q = 215+r.gauss(0,36); x = 1420+math.cos(a)*q*1.5; y = 800+math.sin(a)*q*.62
        if (y < 700 and x < 1330) or y < 640: continue
        h = a+math.pi/2; u, v = math.cos(h)*1.5, math.sin(h)*.62; m = math.hypot(u,v); u, v = u/m, v/m; s = 13+r.random()*8
        P = lambda f, g: f"{x+u*f*s-v*g*s:.1f} {y+v*f*s+u*g*s:.1f}"
        o.append(path(f"M{P(1,0)}Q{P(.2,.62)} {P(-.8,0)}L{P(-1.4,.5)}L{P(-1.4,-.5)}L{P(-.8,0)}Q{P(.2,-.62)} {P(1,0)}Z", OCHRE, 1))
    for i in range(16): o.append(circ(300-i*7+r.uniform(-22,22), 470-i*24, 3+r.random()*8, CREAM, .9))
    return "".join(o)

def child():
    r = random.Random(12); x0, y0 = STAR[2]; o = []
    o.append(path("M-10 905C300 800 560 838 860 868C1200 900 1560 800 1930 850L1930 1090L-10 1090Z", BLUE, .30))
    for i in range(7): o.append(line(f"M-10 {930+i*24}C300 {826+i*28} 560 {862+i*27} 860 {892+i*25}C1200 {924+i*22} 1560 {826+i*28} 1930 {876+i*25}", CREAM if i == 0 else BLUE, .95-.08*i, 11 if i == 0 else 5))
    def pine(x, y, h, k):
        for j in range(5):
            t = j/5; w = h*(.10+.19*t); yy = y-h+h*.86*t
            o.append(path(f"M{x} {yy-h*.05:.0f}Q{x+w*.4:.0f} {yy+h*.13:.0f} {x+w:.0f} {yy+h*.22:.0f}Q{x} {yy+h*.17:.0f} {x-w:.0f} {yy+h*.22:.0f}Q{x-w*.4:.0f} {yy+h*.13:.0f} {x} {yy-h*.05:.0f}Z", TEAL, k*(.65+.35*t), 'stroke="black" stroke-width="3"'))
            o.append(line(f"M{x-w*.93:.0f} {yy+h*.2:.0f}Q{x-w*.4:.0f} {yy+h*.115:.0f} {x-w*.12:.0f} {yy+h*.02:.0f}", CREAM, .8, 4+h*.008))
    for x, y, h, k in [(120,880,430,.95),(290,850,300,.7),(420,850,215,.5),(1840,850,470,.95),(1680,845,330,.75),(1545,850,230,.5),(20,900,300,.6)]: pine(x, y, h, k)
    cx = 800                                               # the child, seen from the side, looking up
    for d in [f"M{cx-58} 735L{cx-66} 838L{cx-14} 838L{cx-8} 735Z", f"M{cx+14} 735L{cx+34} 838L{cx+84} 832L{cx+62} 735Z"]: o.append(path(d, BLUE, .95))
    for dx in (-68, 34): o.append(path(f"M{cx+dx} 836L{cx+dx+54} 836L{cx+dx+58} 860Q{cx+dx+92} 864 {cx+dx+90} 886L{cx+dx-2} 886Z", CREAM, .85))
    o.append(path(f"M{cx-46} 512C{cx-84} 590 {cx-108} 690 {cx-118} 762Q{cx} 794 {cx+108} 760C{cx+100} 680 {cx+76} 590 {cx+46} 512Z", CORAL, .85))
    o.append(line(f"M{cx+30} 530C{cx+56} 620 {cx+72} 700 {cx+76} 770", CORAL, .3, 5))
    for y in (590, 640, 690): o.append(circ(cx+38+(y-590)*.14, y, 6, CREAM, 1))
    o.append(line(f"M{cx-114} 748Q{cx} 780 {cx+104} 746", CREAM, .9, 13))
    o.append(line(f"M{cx-28} 560C{cx-60} 620 {cx-66} 660 {cx-48} 700", CORAL, .3, 6))
    o.append(line(f"M{cx+18} 560L{cx+166} 520", (0,0,0), 1, 60)); o.append(line(f"M{cx+18} 560L{cx+160} 520", CORAL, 1, 46))
    hx, hy = cx+190, 512
    o.append(line(f"M{cx+128} 566L{hx+26} 470C{hx+60} 400 {hx+90} 250 {x0} 236L{x0} {y0-62}", OCHRE, .85, 8))
    o.append(circ(hx, hy, 21, CREAM, 1))
    o.append(path(f"M{cx-70} 470C{cx-104} 380 {cx-50} 306 {cx+26} 312C{cx+70} 318 {cx+88} 350 {cx+84} 372L{cx+58} 520Q{cx-20} 552 {cx-58} 516Z", CORAL, 1))      # hood
    o.append(path(f"M{cx+72} 350C{cx+18} 352 {cx-2} 410 {cx+12} 456C{cx+24} 494 {cx+58} 504 {cx+84} 490C{cx+98} 478 {cx+94} 466 {cx+98} 456L{cx+112} 432Q{cx+100} 420 {cx+98} 398Q{cx+94} 366 {cx+72} 350Z", CREAM, .95, 'stroke="black" stroke-width="5"'))
    o.append(circ(cx+72, 410, 6.5, (0,0,0))); o.append(line(f"M{cx+76} 464Q{cx+84} 466 {cx+92} 458", (0,0,0), 1, 4)); o.append(circ(cx+50, 444, 11, CORAL, .75))
    o.append(line(f"M{cx+70} 346C{cx+6} 344 {cx-16} 412 {cx+2} 462C{cx+14} 500 {cx+50} 516 {cx+84} 504", CREAM, .6, 11))
    o.append(path(f"M{cx-62} 500Q{cx+10} 552 {cx+84} 508L{cx+88} 540Q{cx+8} 584 {cx-68} 532Z", OCHRE, 1, 'stroke="black" stroke-width="4"'))
    o.append(path(f"M{cx-52} 512C{cx-130} 500 {cx-160} 560 {cx-250} 520C{cx-236} 548 {cx-244} 560 {cx-262} 574C{cx-160} 606 {cx-130} 548 {cx-50} 546Z", OCHRE, .95))
    o.append(line(f"M{x0-34} {y0-44}L{x0+34} {y0-44}M{x0-40} {y0+52}L{x0+40} {y0+52}M{x0-34} {y0-44}Q{x0-58} {y0} {x0-40} {y0+52}M{x0+34} {y0-44}Q{x0+58} {y0} {x0+40} {y0+52}M{x0-18} {y0-46}Q{x0} {y0-80} {x0+18} {y0-46}", OCHRE, 1, 8))
    for i in range(20):                                    # light from the lantern
        a = i*math.tau/20; q = 92+(i%2)*14
        if abs(math.sin(a)+1) < .1: continue
        o.append(line(f"M{x0+math.cos(a)*q:.0f} {y0+math.sin(a)*q:.0f}L{x0+math.cos(a)*(q+34):.0f} {y0+math.sin(a)*(q+34):.0f}", OCHRE, .9, 5))
    for i in range(230):                                   # snow
        x, y = r.uniform(0,W), r.uniform(0,860)
        if (cx-270 < x < cx+230 and y > 290) or math.hypot(x-x0,y-y0) < 150: continue
        o.append(circ(x, y, r.uniform(2,6.5), CREAM, .75))
    return "".join(o)

if __name__ == "__main__":
    b = pathlib.Path(__file__).parent/"build"; b.mkdir(exist_ok=True)
    for i, f in enumerate((dandelion, whale, child)):
        (b/f"{i}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><rect width="{W}" height="{H}"/>{f()}</svg>')
