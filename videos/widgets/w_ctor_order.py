# -*- coding: utf-8 -*-
"""Widgets of the ctor_order videos (B01..B07). Class prefix co-. Owned by the ctor_order course agent.

  layers(pfx, rows)   an object drawn as its parts, one row per part, in construction order (top row built first).
      rows: [(html, kind)] with kind in base / member / body / global / local / static / temp / heap
      ids: {pfx}-r{k} the row (hidden until built)   {pfx}-x{k} the "destroyed" mark on row k (hidden)
           {pfx}-n{k} the order badge on row k (hidden; text from badges=[...] when given)
  md(s)               bank text -> html: `code` -> <code>, the rest escaped (options and stems)
"""
import html as _html, re

KIND = {"base": "אב", "member": "שדה", "body": "גוף", "global": "גלובלי", "local": "מקומי", "static": "סטטי",
        "temp": "זמני", "heap": "new"}


def layers(pfx, rows, badges=None, width=560, size=30, shown=False):
    """shown=True: rows and badges visible from the start (a recap)"""
    hh = "" if shown else " h"
    out = []
    for k, (h, kind) in enumerate(rows):
        b = f'<span id="{pfx}-n{k}" class="co-n{hh}">{badges[k]}</span>' if badges else ""
        out.append(f'<div class="co-row {kind}{hh}" id="{pfx}-r{k}">{b}<span class="co-lab">{h}</span>'
                   f'<span class="co-kind">{KIND.get(kind, "")}</span><i id="{pfx}-x{k}" class="co-x h"></i></div>')
    return f'<div class="co-layers" id="{pfx}" style="width:{width}px;font-size:{size}px">{"".join(out)}</div>'


def md(s):
    """bank text -> html. A text with no Hebrew and no backticks (raw program output) is code as a whole"""
    s = s.strip()
    if "`" not in s and not re.search(r"[֐-׿]", s):
        return f"<code>{_html.escape(s)}</code>"
    parts = re.split(r"(`[^`]*`)", s)
    return "".join(f"<code>{_html.escape(p[1:-1])}</code>" if p.startswith("`") and p.endswith("`") and len(p) > 1
                   else _html.escape(p) for p in parts)
