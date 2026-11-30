# -*- coding: utf-8 -*-
"""Pronunciation lexicon for the תכנות מונחה עצמים videos: the shared machinery (tools/video/lexicon_base.py) plus
the course's own terms. Per-course additions go in videos/lex_<course>.py (WORDS, HOMOPHONES, TEX_TOKENS), merged below.

This app is C++: code is shown on screen (w_code.code, <code> in subtitles) and spelled out in Hebrew in say= text:
"אֶס וַואי, בסוגריים אִקְס", "אופרטור שווה", "קוֹנְסְט אֶס הפניה". Letter names: w_code.LET.
The voice misreads Latin letters, so say_hebrew below REFUSES any spoken text that still has one: a subtitle with code
needs P(..., say=...). TeX is rare here (counts, not formulas); it is spoken token by token (TEX_TOKENS).
"""
import re
from lexicon_base import *          # noqa: F401,F403
from lexicon_base import WORDS, SYMBOL, base_tex_say
from lexicon_base import say_hebrew as _base_say_hebrew

# OOP terms whose unvocalized spelling the voice may read wrongly (check with the STT report in CI)
WORDS.update({
    "השמה": "הַשָּׂמָה",
    "השמות": "הַשָּׂמוֹת",
    "בנאי": "בַּנַּאי",
    "בנאים": "בַּנָּאִים",
    "הורס": "הוֹרֵס",
    "הורסים": "הוֹרְסִים",
    "הפניה": "הַפְנָיָה",
})

# meaning-flipping mishearings to flag in the STT report: {what the recognizer wrote: what was said}
HOMOPHONES = {"שלא": "שלו", "הקלה": "הכלה", "לו": "לא", "השמע": "השמה", "בני": "בנאי"}

TEX_TOKENS = {
    r"=": "שווה", r"<": "קטן מ", r">": "גדול מ", r"+": "ועוד", r"-": "פחות", r",": ",",
    r"\cdot": "כפול", r"\times": "כפול", r"\to": "שואף ל", r"\Rightarrow": "גורר",
    "x": "אִקְס", "y": "וַואי", "n": "אֶן", "k": "קֵיי",
}
import importlib, pathlib
for _f in sorted(pathlib.Path(__file__).parent.glob("lex_*.py")):   # per-course additions: lex_virtual.py, …
    _m = importlib.import_module(_f.stem)
    WORDS.update(getattr(_m, "WORDS", {}))
    HOMOPHONES.update(getattr(_m, "HOMOPHONES", {}))
    TEX_TOKENS.update(getattr(_m, "TEX_TOKENS", {}))
for d, s in DIGIT.items():                       # noqa: F405
    TEX_TOKENS[d] = s
_TOK = sorted(TEX_TOKENS, key=len, reverse=True)


def _spell(t):
    """speak a TeX span token by token; None if a token is unknown"""
    t = t.replace(r"\,", " ").replace(r"\ ", " ").replace(r"\mathrm", "").replace(r"\text", "")
    out, i = [], 0
    while i < len(t):
        c = t[i]
        if c in " {}":
            i += 1
            continue
        m = re.match(r"\d+(?:\.\d+)?", t[i:])
        if m and len(m.group(0)) > 1:            # 12, 0.9: as a number (the voice reads numerals well)
            out.append(m.group(0))
            i += m.end()
            continue
        hit = next((k for k in _TOK if t.startswith(k, i)), None)
        if hit is None:
            return None
        out.append(TEX_TOKENS[hit])
        i += len(hit)
    s = " ".join(out).replace(" ,", ",")
    s = re.sub(r"(^|\s)([לבמ])\s+", r"\1\2", s)
    return re.sub(r"\s+", " ", s).strip() or None


def tex_say(tex):
    t = tex.strip()
    if re.fullmatch(r"\d+", t):
        return t
    return _spell(t)


def say_hebrew(s):
    """the shared rules, then a hard stop on Latin letters (code must be spelled out in Hebrew in say=)"""
    out = _base_say_hebrew(s)
    bad = re.findall(r"[A-Za-z]+", out)
    if bad:
        raise ValueError(f"Latin letters in the spoken text {bad}: spell the code out in Hebrew in say=\n  {out}")
    return out
