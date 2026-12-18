# Design System & Engineering Patterns for `paper-presentation-ppt`

Reusable visual tokens, `python-pptx` helpers, and Matplotlib rules verified on Windows + Python 3.10–3.13 + Microsoft PowerPoint (with LibreOffice fallback on Linux/macOS).

---

## 1. Visual Palette & Slide Geometry (16:9 Widescreen)

- Slide size: `13.333"` × `7.5"` (`Inches(13.333)`, `Inches(7.5)`), Blank layout (`prs.slide_layouts[6]`).
- Usable content box: `x = 0.38 .. 12.95` (`w = 12.57"`), `y = 0.86 .. 7.06` (`h = 6.20"`).
- Primary CJK font: `FONT_CN = 'Microsoft YaHei'` (Windows) — always paired with `<a:ea typeface="Microsoft YaHei"/>`.

```python
from pptx.dml.color import RGBColor

C_NAVY   = RGBColor(0x16, 0x32, 0x4F)  # Primary headings / dark hero
C_DARKBG = RGBColor(0x10, 0x24, 0x3B)  # Cover background
C_BLUE   = RGBColor(0x2A, 0x63, 0xB5)  # Theme 1: core methods / main results
C_LBLUE  = RGBColor(0xEB, 0xF3, 0xFC)
C_TEAL   = RGBColor(0x0F, 0x7F, 0x80)  # Theme 2: comparisons / secondary tasks
C_LTEAL  = RGBColor(0xE6, 0xF5, 0xF5)
C_CORAL  = RGBColor(0xC8, 0x51, 0x3B)  # Theme 3: spatial / key highlights / boundaries
C_LCORAL = RGBColor(0xFD, 0xF0, 0xED)
C_PURPLE = RGBColor(0x66, 0x48, 0x9D)  # Theme 4: ablations / disease / systems
C_LPURP  = RGBColor(0xF1, 0xEC, 0xF9)
C_AMBER  = RGBColor(0xB8, 0x6E, 0x0E)  # Callout / caveat accent
C_LAMBER = RGBColor(0xFE, 0xF6, 0xE7)
C_SLATE  = RGBColor(0x4B, 0x5B, 0x6E)  # Experiment bullet symbols
C_LSLATE = RGBColor(0xF4, 0xF7, 0xFB)
C_BORDER = RGBColor(0xD0, 0xDC, 0xEA)
C_TEXT   = RGBColor(0x1A, 0x24, 0x33)
C_MUTED  = RGBColor(0x70, 0x80, 0x94)
C_WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
```

---

## 2. Critical `python-pptx` Helpers

### Fix CJK Font Fallback (`SimSun` bug)
Setting only `run.font.name = 'Microsoft YaHei'` causes pure-Chinese runs to fall back to `SimSun` in PowerPoint. Always attach `<a:ea>` to every run:

```python
from pptx.oxml.xmlchemy import OxmlElement

def _set_ea_font(run, font='Microsoft YaHei'):
    ea = OxmlElement('a:ea')
    ea.set('typeface', font)
    run._r.get_or_add_rPr().append(ea)
```

### Aspect-Preserving Image Fit with Crisp White Frame

```python
from PIL import Image
from pptx.util import Inches

def fit_image(slide, img_path, x, y, max_w, max_h, center_h=True, center_v=True, border=False):
    im = Image.open(img_path)
    iw, ih = im.size
    aspect = iw / ih
    if max_w / max_h > aspect:
        fh = max_h
        fw = fh * aspect
    else:
        fw = max_w
        fh = fw / aspect
    fx = x + (max_w - fw) / 2 if center_h else x
    fy = y + (max_h - fh) / 2 if center_v else y
    if border:
        add_rect(slide, fx - 0.03, fy - 0.03, fw + 0.06, fh + 0.06,
                 fill_color=C_WHITE, line_color=C_BORDER, line_pt=0.75)
    slide.shapes.add_picture(img_path, Inches(fx), Inches(fy), width=Inches(fw), height=Inches(fh))
    return fx, fy, fw, fh
```

### Unified 2-Part Bulleted Narrative Box (Bold Mini-Headings Only!)
Supports both full-width bottom 2-column bars (`horizontal=True`) and right vertical sidebars (`horizontal=False`). Only the short lead-in prefix up to the first `：` is bolded; all body text stays regular weight.

```python
from pptx.util import Inches, Pt
from pptx.enum.text import MSO_ANCHOR

def _fill_bullet_tf(tf, items, font_size, line_spacing, space_after, text_color, lead_color, bullet_color):
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.02)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for idx, txt in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after if idx < len(items) - 1 else 0)
        p.line_spacing = line_spacing

        r0 = p.add_run()
        r0.text = '▸ '
        r0.font.name = FONT_CN
        r0.font.size = Pt(font_size)
        r0.font.bold = True
        r0.font.color.rgb = bullet_color
        _set_ea_font(r0, FONT_CN)

        if '：' in txt:
            lead, rest = txt.split('：', 1)
            r1 = p.add_run()
            r1.text = lead + '：'
            r1.font.name = FONT_CN
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = lead_color
            _set_ea_font(r1, FONT_CN)

            r2 = p.add_run()
            r2.text = rest
            r2.font.name = FONT_CN
            r2.font.size = Pt(font_size)
            r2.font.bold = False
            r2.font.color.rgb = text_color
            _set_ea_font(r2, FONT_CN)
        else:
            r1 = p.add_run()
            r1.text = txt
            r1.font.name = FONT_CN
            r1.font.size = Pt(font_size)
            r1.font.bold = False
            r1.font.color.rgb = text_color
            _set_ea_font(r1, FONT_CN)


def add_narrative_box(slide, x, y, w, h, items1, items2, accent=C_BLUE, bg=C_LSLATE,
                      font_size=9.3, line_spacing=1.18, space_after=4.5,
                      horizontal=False, split_ratio=0.50):
    add_rect(slide, x, y, w, h, fill_color=bg, line_color=C_BORDER, line_pt=1.0, rounded=True)
    if horizontal:
        add_rect(slide, x, y, 0.10, h, fill_color=accent, line_color=None, rounded=False)
        inner_x, inner_w, gap = x + 0.18, w - 0.30, 0.24
        w1 = (inner_w - gap) * split_ratio
        w2 = (inner_w - gap) * (1.0 - split_ratio)
        div_x = inner_x + w1 + gap / 2

        tb1 = slide.shapes.add_textbox(Inches(inner_x), Inches(y + 0.06), Inches(w1), Inches(h - 0.12))
        _fill_bullet_tf(tb1.text_frame, items1, font_size, line_spacing, space_after, C_TEXT, C_NAVY, C_SLATE)

        add_rect(slide, div_x, y + 0.14, 0.018, h - 0.28, fill_color=accent)

        tb2 = slide.shapes.add_textbox(Inches(div_x + gap / 2), Inches(y + 0.06), Inches(w2), Inches(h - 0.12))
        _fill_bullet_tf(tb2.text_frame, items2, font_size, line_spacing, space_after, C_TEXT, accent, accent)
    else:
        add_rect(slide, x, y, w, 0.07, fill_color=accent, line_color=None, rounded=False)
        inner_y, inner_h, gap = y + 0.12, h - 0.20, 0.18
        h1 = (inner_h - gap) * split_ratio
        h2 = (inner_h - gap) * (1.0 - split_ratio)
        split_y = inner_y + h1 + gap / 2

        tb1 = slide.shapes.add_textbox(Inches(x + 0.13), Inches(inner_y), Inches(w - 0.26), Inches(h1))
        _fill_bullet_tf(tb1.text_frame, items1, font_size, line_spacing, space_after, C_TEXT, C_NAVY, C_SLATE)

        add_rect(slide, x + 0.16, split_y, w - 0.32, 0.018, fill_color=accent)

        tb2 = slide.shapes.add_textbox(Inches(x + 0.13), Inches(split_y + gap / 2), Inches(w - 0.26), Inches(h2))
        _fill_bullet_tf(tb2.text_frame, items2, font_size, line_spacing, space_after, C_TEXT, accent, accent)
```

---

## 3. Matplotlib Custom Diagram Rules (300 DPI)

```python
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['mathtext.fontset'] = 'dejavusans'
```

- **Avoid missing Unicode glyphs**: Never use Unicode subscripts (`₀₁₂ᵢⱼ`), combining accents (`c̃`, `x̂`), or checkmarks (`✓`); use mathtext (`$x_i$`, `$\tilde{c}_i$`, `$\hat{x}_j$`) and plain Unicode arrows (`→`). Never use `\xrightarrow`.
- **No inline complex shell quotes**: Always write build and diagram scripts to `.py` files inside `_work/` before running them.
- **P02 Author Network Portraits**: Crop headshots to circles via PIL `ImageDraw.ellipse` alpha masks before embedding with `OffsetImage`, and visually verify each headshot against the real researcher before rendering.
