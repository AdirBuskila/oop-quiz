# -*- coding: utf-8 -*-
"""Widgets of the virtual course videos (V01-V07). Classes are prefixed vt-. Pure HTML, no TeX.

  table(pfx, head, rows, shown=(0,), code_cols=(0,), size=26)
      a call table: one row per call, e.g. columns  call | declared type | real object | virtual? | runs.
      cell ids {pfx}-{i}-{j} (row i from 0, column j from 0); cells of columns not in `shown` start hidden.
      row highlight ids {pfx}-r{i} (hidden). Columns in code_cols are Consolas LTR.
  obj(pfx, title, parts)
      an object drawn as stacked parts: parts = [(text, kind)], kind "base" / "derived" / "lost".
      ids {pfx} (the whole box), {pfx}-p{k} (part k).
"""
import html as _html


def esc(s):
    return _html.escape(s, quote=True)


def table(pfx, head, rows, shown=(0,), code_cols=(0,), size=26):
    th = "".join(f"<th>{h}</th>" for h in head)
    body = []
    for i, row in enumerate(rows):
        tds = []
        for j, cell in enumerate(row):
            cls = ("vt-c " if j in code_cols else "") + ("" if j in shown else "h")
            tds.append(f'<td id="{pfx}-{i}-{j}" class="{cls.strip()}">{cell}</td>')
        body.append(f'<tr><td class="vt-hlc"><i id="{pfx}-r{i}" class="vt-hl h"></i></td>{"".join(tds)}</tr>')
    return (f'<table class="vt-tbl" id="{pfx}" style="font-size:{size}px"><thead><tr><th class="vt-hlc"></th>{th}</tr></thead>'
            f'<tbody>{"".join(body)}</tbody></table>')


def obj(pfx, title, parts, hidden=True):
    ps = "".join(f'<div id="{pfx}-p{k}" class="vt-part {kind}">{t}</div>' for k, (t, kind) in enumerate(parts))
    return (f'<div id="{pfx}" class="vt-obj{" h" if hidden else ""}"><div class="vt-otl">{title}</div>{ps}</div>')


def chain(pfx, classes, size=30):
    """an inheritance chain drawn top (base) to bottom (most derived). classes = [(name, member_html)];
    member_html "" = the class writes nothing of its own. ids {pfx}-k{i} highlight ring on class i (hidden),
    {pfx}-n{i} the member line of class i (shown with the chain), {pfx}-a{i} the arrow above class i (i >= 1)."""
    out = [f'<div class="vt-chain" id="{pfx}" style="font-size:{size}px">']
    for i, (name, mem) in enumerate(classes):
        if i:
            out.append(f'<div class="vt-arr" id="{pfx}-a{i}">▲</div>')
        m = mem or '<span class="vt-none">(אין גרסה משלה)</span>'
        out.append(f'<div class="vt-cls"><i id="{pfx}-k{i}" class="vt-ring h"></i><div class="vt-cn">{esc(name)}</div>'
                   f'<div class="vt-cm" id="{pfx}-n{i}">{m}</div></div>')
    out.append("</div>")
    return "".join(out)
