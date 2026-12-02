"""Олимпиада тесттерін Word-қа шығару: python3 export_docx.py <json-dir> <out-dir>
Әр сынып – бір файл: барлық нұсқа, соңында жауап кілті. Жауап нұсқаларының реті детерминделген
(сынып, нұсқа, сұрақ бойынша), дұрыс жауап әріптерге біркелкі тарайды."""
import json, random, sys, os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

SRC, OUT = sys.argv[1], sys.argv[2]
G_TITLE = "7-сынып · Олимпиада тақырыптары бойынша"
L = "ABCDE"
SECTIONS = [(1, "1–15 сұрақтар – 1 ұпайдан"), (2, "16–25 сұрақтар – 2 ұпайдан"), (3, "26–30 сұрақтар – 3 ұпайдан")]

def base_style(doc):
    st = doc.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(12)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    st.paragraph_format.space_after = Pt(0); st.paragraph_format.line_spacing = 1.08
    for s in doc.sections:
        s.top_margin = s.bottom_margin = Cm(1.8); s.left_margin = Cm(2.0); s.right_margin = Cm(1.5)

def para(doc, text="", bold=False, size=None, align=None, after=0, before=0, italic=False, color=None, keep=False):
    p = doc.add_paragraph(); r = p.add_run(text); r.bold = bold; r.italic = italic
    if size: r.font.size = Pt(size)
    if color: r.font.color.rgb = RGBColor(*color)
    if align is not None: p.alignment = align
    p.paragraph_format.space_after = Pt(after); p.paragraph_format.space_before = Pt(before)
    if keep: p.paragraph_format.keep_with_next = True
    return p

def page_break(doc):
    doc.add_paragraph().add_run().add_break(__import__("docx").enum.text.WD_BREAK.PAGE)

def shade(cell, hex_):
    tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hex_); tcPr.append(sh)

for g in (7,):
    d = json.load(open(os.path.join(SRC, "exp_7lit.json")))[0]["d"]
    Q = {q["id"]: q for q in d["qs"]}
    doc = Document(); base_style(doc)
    keys = []
    # титул
    para(doc, "ОЛИМПИАДА KZ", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, after=6)
    para(doc, "Қазақ әдебиеті · 7–8 сынып", bold=True, size=20, align=WD_ALIGN_PARAGRAPH.CENTER, after=6)
    para(doc, f"Олимпиада тақырыптары бойынша тест: {len(d['vars'])} нұсқа", size=14, align=WD_ALIGN_PARAGRAPH.CENTER, after=18)
    para(doc, "Әр нұсқада 30 сұрақ, 5 жауап нұсқасы (A–E), тек бір жауап дұрыс.", align=WD_ALIGN_PARAGRAPH.CENTER, after=4)
    para(doc, "1–15 сұрақ – 1 ұпай, 16–25 сұрақ – 2 ұпай, 26–30 сұрақ – 3 ұпай. Барлығы 50 ұпай.", align=WD_ALIGN_PARAGRAPH.CENTER, after=4)
    para(doc, "Жауап кілті файлдың соңында берілген.", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=4)
    for v in d["vars"]:
        page_break(doc)
        n = v["n"]
        items = sorted((Q[i] for i in v["ids"]), key=lambda q: (q["p"], v["ids"].index(q["id"])))
        para(doc, f"Әдебиет · {n}-нұсқа", bold=True, size=15, align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
        para(doc, "Аты-жөні: ______________________________   Сынып: ______   Ұпай: ____ / 50", size=11, align=WD_ALIGN_PARAGRAPH.CENTER, after=8)
        key = []; num = 0
        for pts, title in SECTIONS:
            para(doc, title, bold=True, size=12, before=8, after=4, color=(0x1F, 0x3F, 0xBF), keep=True)
            for q in [x for x in items if x["p"] == pts]:
                num += 1
                opts = list(q["o"]); order = list(range(len(opts)))
                random.Random(f"{g}-{n}-{q['id']}").shuffle(order)
                key.append(L[order.index(0)])
                p = para(doc, "", before=5, after=2, keep=True)
                r = p.add_run(f"{num}. "); r.bold = True
                lines = q["q"].split("\n")
                for li, line in enumerate(lines):
                    rr = p.add_run(line)
                    if li < len(lines) - 1: rr.add_break()
                for k, oi in enumerate(order):
                    op = para(doc, f"{L[k]}) {opts[oi]}", after=0, keep=(k < len(order) - 1))
                    op.paragraph_format.left_indent = Cm(0.6)
        keys.append((n, key))
    # жауап кілті
    page_break(doc)
    para(doc, "Жауап кілті · Қазақ әдебиеті", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, after=10)
    for n, key in keys:
        para(doc, f"{n}-нұсқа", bold=True, before=6, after=2, keep=True)
        t = doc.add_table(rows=6, cols=10); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for blk in range(3):
            for c in range(10):
                i = blk * 10 + c
                hc, ac = t.cell(blk * 2, c), t.cell(blk * 2 + 1, c)
                hc.text = str(i + 1); ac.text = key[i]
                shade(hc, "E6ECFB")
                for cell, b in ((hc, False), (ac, True)):
                    pp = cell.paragraphs[0]; pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    for rn in pp.runs: rn.font.size = Pt(10); rn.bold = b
                    pp.paragraph_format.keep_with_next = True  # кесте бір бетте бүтін тұрсын
        for row in t.rows:
            trPr = row._tr.get_or_add_trPr(); cs = OxmlElement("w:cantSplit"); trPr.append(cs)
        for c in t.rows[-1].cells: c.paragraphs[0].paragraph_format.keep_with_next = False
    fn = os.path.join(OUT, "7-8-synyp_adebiet_olimpiada_taqyryptary_5_nusqa.docx")
    doc.save(fn)
    from collections import Counter
    print(g, len(keys), "нұсқа", dict(Counter(x for _, k in keys for x in k)), fn)
