# -*- coding: utf-8 -*-
"""Shared C++ widgets for the oop videos (every course uses them; owned by the setup, course agents do not edit it).

Verification
  run(src)       compile (clang++ -std=c++17) and run; returns stdout with whitespace collapsed ("N C C A").
                 Asserts that it compiles and exits 0. `#include <iostream>` + `using namespace std;` are prepended.
  compiles(src)  True/False, for "does it compile?" verdicts (errors(src) returns the compiler's error lines).
  Results are cached in videos/cpp_cache/<sha>.json (committed): the cloud runners have no clang++, so there a
  script's asserts read the cache, and a source that was never compiled locally fails the build. Run every script
  locally (vid.py --layout --no-render) after any change to its C++, so the cache has it.

Stage
  code(pfx, src, tags=None, start=1, numbers=True)   an LTR code block, Consolas, light syntax colours.
      ids: {pfx}-hl{n}  highlight bar on line n (hidden)      {pfx}-t{n}  tag next to line n (hidden), from tags={n: html}
           {pfx}-l{n}   the line itself (always visible)
  outstrip(pfx, toks, label="פלט")   the program's output, one token per box: {pfx}-o{k} (hidden)
  tags={n: kind} with kind in TAGS ("ctor" בנאי, "copy" בנאי העתקה, "assign" השמה, "dtor" הורס), or
  tags={n: (html, kind)} for your own text; kinds with colours: ctor copy assign dtor none bad ok

Speech
  LET["b"] = "בִּי": letter names for one-letter identifiers in say= text (no Latin letters may reach the voice;
  videos/lexicon.py refuses them). Spell code out by hand: "אֶס וַואי, בסוגריים אִקְס".
"""
import hashlib, html as _html, json, os, pathlib, re, subprocess, tempfile

VIDEOS = pathlib.Path(__file__).resolve().parents[1]
CACHE = VIDEOS / "cpp_cache"
CXX = os.environ.get("VIDEO_CXX") or r"C:\Users\Adir\AppData\Local\Programs\Swift\Toolchains\6.1.0+Asserts\usr\bin\clang++.exe"
PRE = "#include <iostream>\n#include <string>\n#include <vector>\nusing namespace std;\n"

LET = {"a": "אֵיי", "b": "בִּי", "c": "סִי", "d": "דִּי", "e": "אִי", "f": "אֶף", "g": "גִ'י", "h": "אֵייץ'", "i": "אַיי",
       "j": "גֵ'יי", "k": "קֵיי", "l": "אֶל", "m": "אֶם", "n": "אֶן", "o": "אוֹ", "p": "פִּי", "q": "קְיוּ", "r": "אָר",
       "s": "אֶס", "t": "טִי", "u": "יוּ", "v": "וִי", "w": "דַּאבֶּל יוּ", "x": "אִקְס", "y": "וַואי", "z": "זֶד"}


# ----------------------------------------------------------------------------- compile + run (cached)
def _compile_run(src):
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="vid_cpp_"))
    f, exe = tmp / "t.cpp", tmp / "t.exe"
    f.write_text(src, encoding="utf-8")
    r = subprocess.run([CXX, "-std=c++17", "-w", str(f), "-o", str(exe)], capture_output=True, text=True)
    if r.returncode != 0:
        errs = [ln for ln in r.stderr.splitlines() if " error: " in ln]
        return {"status": "CERR", "out": "", "errors": [re.sub(r"^.*?t\.cpp:", "", e) for e in errs]}
    p = subprocess.run([str(exe)], capture_output=True, text=True, timeout=20)
    return {"status": "OK" if p.returncode == 0 else f"EXIT {p.returncode}", "out": p.stdout, "errors": []}


def _result(src):
    full = PRE + src
    h = hashlib.sha1(full.replace("\r\n", "\n").encode("utf-8")).hexdigest()[:20]
    cf = CACHE / f"{h}.json"
    if os.path.exists(CXX):
        res = _compile_run(full)
        CACHE.mkdir(exist_ok=True)
        rec = {**res, "src": full}
        if not cf.exists() or json.loads(cf.read_text(encoding="utf-8")) != rec:
            cf.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
        return res
    if not cf.exists():
        raise AssertionError(f"no clang++ here and no cached result for this C++ ({cf.name}); run the script locally:\n{src}")
    return json.loads(cf.read_text(encoding="utf-8"))


def run(src):
    r = _result(src)
    assert r["status"] == "OK", f"{r['status']}: {r['errors']}\n{src}"
    return re.sub(r"\s+", " ", r["out"]).strip()


def compiles(src):
    return _result(src)["status"] != "CERR"


def errors(src):
    return _result(src)["errors"]


# ----------------------------------------------------------------------------- stage
KW = ("class struct public private protected virtual const static friend operator return this new delete "
      "explicit void int double char bool float long unsigned auto override using namespace template typename "
      "if else for while true false nullptr").split()
TOK = re.compile(r'(?P<com>//.*)|(?P<str>"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')|(?P<num>\b\d+(?:\.\d+)?\b)'
                 r'|(?P<id>[A-Za-z_]\w*)|(?P<sp>\s+)|(?P<op>.)')


def esc(s):
    return _html.escape(s, quote=True)


def colour(line):
    out = []
    for m in TOK.finditer(line):
        k, v = m.lastgroup, m.group(0)
        if k == "com":
            out.append(f'<span class="cx-com">{esc(v)}</span>')
        elif k == "str":
            out.append(f'<span class="cx-str">{esc(v)}</span>')
        elif k == "num":
            out.append(f'<span class="cx-num">{esc(v)}</span>')
        elif k == "id" and v in KW:
            out.append(f'<span class="cx-kw">{esc(v)}</span>')
        elif k == "id" and v in ("cout", "endl", "std"):
            out.append(f'<span class="cx-lib">{esc(v)}</span>')
        else:
            out.append(esc(v))
    return "".join(out)


TAGS = {"ctor": "בנאי", "copy": "בנאי העתקה", "assign": "השמה", "dtor": "הורס"}


def code(pfx, src, tags=None, start=1, numbers=True, size=None):
    """src: the code exactly as compiled (minus the PRE lines). tags: {line number: (html, kind)} or {n: kind}"""
    tags = dict(tags or {})
    rows = []
    for i, line in enumerate(src.rstrip("\n").split("\n")):
        n = start + i
        num = f'<span class="cx-n">{n}</span>' if numbers else ""
        t = tags.get(n)
        if isinstance(t, str):
            t = (TAGS[t], t)
        tg = f'<span id="{pfx}-t{n}" class="cx-tag {t[1]} h">{t[0]}</span>' if t else ""
        rows.append(f'<div class="cx-line" id="{pfx}-l{n}"><i id="{pfx}-hl{n}" class="cx-hl h"></i>{num}'
                    f'<span class="cx-src">{colour(line) or "&#8203;"}</span>{tg}</div>')
    st = f' style="font-size:{size}px"' if size else ""
    return f'<div class="cx-code" id="{pfx}" dir="ltr"{st}>{"".join(rows)}</div>'


def outstrip(pfx, toks, label="פלט"):
    boxes = "".join(f'<span id="{pfx}-o{k}" class="cx-tok h">{esc(t)}</span>' for k, t in enumerate(toks))
    return (f'<div class="cx-out" id="{pfx}"><span class="cx-olbl">{label}</span>'
            f'<span class="cx-otoks" dir="ltr">{boxes}</span></div>')
