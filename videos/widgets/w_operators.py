# -*- coding: utf-8 -*-
"""Widgets of the operators course videos (O01-O07). Owned by the operators course agent; class prefix opx-.

  rewrite(pfx, rows, head=("הביטוי", "הקריאה"))   a two-column table: what you write -> the call the compiler makes.
      rows = [(expr, call, note)] (code strings; note is optional Hebrew html). ids: {pfx}-r{k} (row k, hidden),
      {pfx}-c{k} (the call cell of row k, hidden: reveal it after the row)
  mono(s)   inline code (Consolas, LTR) for tags and table cells
"""
import html as _html

from w_code import colour


def mono(s):
    return f'<span class="opx-c" dir="ltr">{colour(s)}</span>'


def rewrite(pfx, rows, head=("הביטוי", "הקריאה"), size=None):
    third = any(len(r) > 2 and r[2] for r in rows)
    th = f"<th>{head[0]}</th><th>{head[1]}</th>" + ("<th></th>" if third else "")
    body = []
    for k, r in enumerate(rows):
        expr, call = r[0], r[1]
        note = r[2] if len(r) > 2 else ""
        nt = f'<td class="opx-note">{note}</td>' if third else ""
        body.append(f'<tr id="{pfx}-r{k}" class="h"><td>{mono(expr)}</td>'
                    f'<td><span id="{pfx}-c{k}" class="h">{mono(call)}</span></td>{nt}</tr>')
    st = f' style="font-size:{size}px"' if size else ""
    return f'<table class="opx-tab" id="{pfx}"{st}><thead><tr>{th}</tr></thead><tbody>{"".join(body)}</tbody></table>'


def esc(s):
    return _html.escape(s, quote=True)
