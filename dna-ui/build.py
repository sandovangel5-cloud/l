#!/usr/bin/env python3
"""Генерира dna.css, DNA.Light.xaml, DNA.Dark.xaml и demo.html от tokens.json и src/."""
import json, re, xml.dom.minidom
from pathlib import Path

R = Path(__file__).resolve().parent
t = json.loads((R / "tokens.json").read_text("utf-8"))
src = lambda n: (R / "src" / n).read_text("utf-8")
out = lambda n, s: (R / n).write_text(s, "utf-8")
kebab = lambda s: re.sub("([A-Z])", r"-\1", s).lower()
pascal = lambda s: s[0].upper() + s[1:]
f, L, D = t["font"], t["color"]["light"], t["color"]["dark"]
assert L.keys() == D.keys(), "Светлата и тъмната тема трябва да имат еднакви цветове"

v = [f"--font-ui:'{f['ui']}','{f['uiFallback']}',system-ui,sans-serif",
     f"--font-mono:'{f['mono']}',{f['monoFallback']},monospace"]
v += [f"--size-{k}:{n}px" for k, n in t["size"].items()]
v += [f"--space-{k}:{n}px" for k, n in t["space"].items()]
v += [f"--{kebab(k)}:{n}px" for k, n in t["shape"].items()]
v += [f"--{kebab(k)}:light-dark({L[k]},{D[k]})" for k in L]
css = ("/* Генериран файл. Променяй tokens.json или src/components.css и пусни build.py */\n"
       ":root{color-scheme:light dark;\n  " + ";\n  ".join(v) + "}\n"
       ":root[data-theme=light]{color-scheme:light}\n:root[data-theme=dark]{color-scheme:dark}\n" + src("components.css"))
out("dna.css", css)
out("demo.html", src("demo.html").replace("@@CSS@@", css))

# Приложенията са по един файл: стилът се влага между маркерите
for app in R.parent.glob("*/index.html"):
    h = app.read_text("utf-8")
    n = re.sub(r"/\*DNA\*/.*?/\*END DNA\*/", lambda _: f"/*DNA*/\n{css}/*END DNA*/", h, flags=re.S)
    if n != h:
        app.write_text(n, "utf-8")

for name, c in (("Light", L), ("Dark", D)):
    x = [f'<SolidColorBrush x:Key="{pascal(k)}" Color="{h}"/>' for k, h in c.items()]
    x += [f'<FontFamily x:Key="FontUi">{f["ui"]}, {f["uiFallback"]}</FontFamily>',
          f'<FontFamily x:Key="FontMono">{f["mono"]}, {f["monoFallback"]}</FontFamily>']
    x += [f'<sys:Double x:Key="Size{pascal(k)}">{n}</sys:Double>' for k, n in t["size"].items()]
    x += [f'<sys:Double x:Key="Control">{t["shape"]["control"]}</sys:Double>',
          f'<CornerRadius x:Key="Radius">{t["shape"]["radius"]}</CornerRadius>']
    s = src("theme.xaml").replace("@@TOKENS@@", "\n".join("  " + i for i in x))
    xml.dom.minidom.parseString(s.encode("utf-8"))
    keys = set(re.findall(r'x:Key="(\w+)"', s))
    missing = set(re.findall(r"\{StaticResource (\w+)\}", s)) - keys
    assert not missing, f"Липсват ресурси: {missing}"
    out(f"DNA.{name}.xaml", s)

def lum(h):
    q = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]
    q = [a / 12.92 if a <= .04045 else ((a + .055) / 1.055) ** 2.4 for a in q]
    return .2126 * q[0] + .7152 * q[1] + .0722 * q[2]
for name, c in (("light", L), ("dark", D)):
    for a, b in [("ink", "bg"), ("mute", "bg"), ("mute", "surface"), ("onAccent", "accent"), ("accent", "surface"),
                 ("danger", "surface"), ("warn", "surface"), ("ok", "surface")]:
        x, y = sorted((lum(c[a]), lum(c[b])))
        r = (y + .05) / (x + .05)
        assert r >= 4.5, f"{name}: {a} върху {b} е само {r:.2f}:1"
print("Готово")
