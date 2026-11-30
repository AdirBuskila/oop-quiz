# -*- coding: utf-8 -*-
"""B04 · גלובליים, מקומיים וסטטיים — video script (build: tools/video/vid.py B04).

Source: courses/ctor_order/C04.js (lesson + goal). Exam anchor: 23B-A-Q4 (statics a1/a4, globals a3/a7, locals:
`2651473`), which no guided quiz uses.
Twin check: the boss items 23B-B-Q13, 24B-B-Q11, 25B-A-Q5 are different programs; 23B-A-Q4 is not a copy of any.
Avoided: the C04 quiz programs (T g(1) with +n/-n in every form: g + local, g1/g2, a/static s/b, f() twice,
an uncalled f, g + f + static b), the other C0x quiz programs and the C07 boss items. The worked example uses a new
class W printing +name/-name, with a global, a function called twice with a local and a static, and an inner block.
Every output is compiled and run with clang++ (w_code.run, cached in videos/cpp_cache/).
"""
from vid import P, Scene, Video, show, hide, BANK
import re
import stage as st
import w_code as cx
import w_ctor_order as co
from w_code import LET as L

# ---------------------------------------------------------------- example: global, a function called twice, a block
SRC1 = """struct W {
    const char* s;
    W(const char* s) : s(s) { cout << "+" << s << " "; }
    ~W() { cout << "-" << s << " "; }
};
W g("g");
void f() {
    W loc("loc");
    static W st("st");
}
int main() {
    cout << "main ";
    f();
    {
        W in("in");
    }
    f();
    cout << "end ";
}"""
OUT1 = cx.run(SRC1).split()
assert OUT1 == ["+g", "main", "+loc", "+st", "-loc", "+in", "-in", "+loc", "-loc", "end", "-st", "-g"]

# ---------------------------------------------------------------- exam 23B-A-Q4
Q = BANK["23B-A-Q4"]
EX = re.search(r"```cpp\n(.*?)\n```", Q["question"], re.S).group(1)
EXOUT = cx.run(EX)
assert EXOUT == "2651473"
OPTS = [(o["id"], co.md(o["value"])) for o in Q["options"]]
KEY = next(o["id"] for o in Q["options"] if o["value"].strip() == EXOUT)
assert KEY == Q["correctId"] == "a"
# construction order (print in the constructor too): 3 7 before main, then 4 5 1 2 6
SPY = EX.replace("A(int i) { this->i = i; }", "A(int i) { this->i = i; cout << \"+\" << i << \" \"; }") \
        .replace("~A() { cout << i; }", "~A() { cout << \"-\" << i << \" \"; }")
assert cx.run(SPY).split() == ["+3", "+7", "+4", "+5", "+1", "+2", "-2", "+6", "-6", "-5", "-1", "-4", "-7", "-3"]
EXL = EX.split("\n")
ln = lambda s: EXL.index(s) + 1
L1, L2, L3, L7 = ln("    static A a1(1);"), ln("    A a2(2);"), ln("A a3(3);"), ln("A a7(7);")
L4, L5, LF, L6 = ln("    static A a4(4);"), ln("    A a5(5);"), ln("    f();"), ln("    A a6(6);")
LRET = ln("    return 0;")
DIG = ["2", "6", "5", "1", "4", "7", "3"]
assert "".join(DIG) == EXOUT
WRONG = {o["id"]: o["value"] for o in Q["options"] if o["id"] != KEY}

# ---------------------------------------------------------------- stage pieces
def table(p):
    return ('<table class="delta co-tab" dir="rtl"><thead><tr><th>סוג</th><th>נבנה</th><th>נהרס</th></tr></thead><tbody>'
         f'<tr id="{p}-g" class="h"><td>גלובלי</td><td>לפני הפונקציה הראשית</td><td>אחרי הפונקציה הראשית</td></tr>'
         f'<tr id="{p}-l" class="h"><td>מקומי</td><td>כשמגיעים לשורה</td><td>בסוף הבלוק שלו</td></tr>'
         f'<tr id="{p}-s" class="h"><td>סטטי מקומי</td><td>בפעם הראשונה שמגיעים לשורה</td><td>אחרי הפונקציה הראשית</td></tr>'
         '</tbody></table>')
code1 = cx.code("a", SRC1, tags={6: ("גלובלי", "ctor"), 8: ("מקומי", "ctor"), 9: ("סטטי", "ctor"),
                                 15: ("מקומי לבלוק", "ctor")}, size=23)
out1 = cx.outstrip("ao", OUT1)
code_ex = cx.code("e", EX, tags={L1: ("סטטי", "none"), L3: ("גלובלי", "none"), L7: ("גלובלי", "none"),
                                 L4: ("סטטי", "none")}, size=22)
out_ex = cx.outstrip("eo", DIG)

PL, MI = "פלוס", "מינוס"
ST, LOC, IN = "סְט", "לוֹק", "אִין"
G = L["g"]


def step(pfx, line, toks, prev=()):
    return hide(*[f"{pfx}-hl{p}" for p in prev]) + show(f"{pfx}-hl{line}") + show(*[f"{pfx}o-o{k}" for k in toks])


# ---------------------------------------------------------------- scenes
title = Scene("title", "", [
    P("בסרטון הזה נסדר על ציר הזמן שלושה סוגי משתנים: גלובליים, מקומיים, וסטטיים מקומיים."),
    P("לכל סוג יש רגע משלו שבו הוא נבנה, ורגע משלו שבו הוא נהרס."),
    P("ובסוף נפתור שאלה אמיתית ממבחן.", hold=0.4),
], stage='<div class="kicker">B04 · סדר בנייה והריסה</div><h1>גלובליים, מקומיים וסטטיים</h1>'
         '<p>לסדר בזמן את הבנייה וההריסה של משתנים גלובליים, מקומיים וסטטיים מקומיים.</p>', layout="title")

idea = Scene("idea", "שלושה סוגים", [
    P("משתנה גלובלי מוגדר מחוץ לכל פונקציה. הוא נבנה עוד לפני שהפונקציה הראשית מתחילה, לפי הסדר בקובץ.",
      do=show("t-g")),
    P("והוא נהרס רק אחרי שהפונקציה הראשית מסתיימת."),
    P("משתנה מקומי נבנה כשהביצוע מגיע לשורה שלו, ונהרס בסוף הבלוק שבו הוא מוגדר.", do=show("t-l")),
    P("משתנה סטטי מקומי מוגדר בתוך פונקציה, עם המילה סטטי. הוא נבנה רק בפעם הראשונה שמגיעים לשורה שלו.",
      do=show("t-s")),
    P("בקריאות הבאות הוא כבר קיים, ולא נבנה שוב. והוא חי עד סוף התכנית."),
    P("ובסוף התכנית, הגלובליים והסטטיים נהרסים בסדר הפוך לסדר שבו הסתיימה הבנייה שלהם.", do=show("i-r1"), hold=0.4),
], stage=f'<div class="cx-stack">{table('t')}</div>',
   panel=st.card("i-r1", "rule", "🔑 אחרי הפונקציה הראשית: גלובליים וסטטיים, <b>הפוך לסדר הבנייה</b>"))

ex1 = Scene("ex1", "ציר הזמן", [
    P("מחלקה <code>W</code> מדפיסה פלוס ושם בבנייה, ומינוס ושם בהריסה.",
      say=f"המחלקה {L['w']} מדפיסה פלוס ושם בבנייה, ומינוס ושם בהריסה.", do=show("a", "ao")),
    P("עוד לפני הפונקציה הראשית נבנה הגלובלי <code>g</code>: <code>+g</code>.",
      say=f"עוד לפני הפונקציה הראשית נבנה הגלובלי {G}: מודפס {PL} {G}.", do=show("a-t6") + step("a", 6, [0])),
    P("עכשיו הפונקציה הראשית מדפיסה <code>main</code>, וקוראת ל-<code>f</code> בפעם הראשונה.",
      say=f"עכשיו הפונקציה הראשית מדפיסה מֵיין, וקוראת ל{L['f']} בפעם הראשונה.", do=step("a", 12, [1], [6])),
    P("ב-<code>f</code> נבנה המקומי <code>loc</code>, ואחריו הסטטי <code>st</code>.",
      say=f"ב{L['f']} נבנה המקומי {LOC}, ואחריו הסטטי {ST}.",
      do=hide("a-hl12") + show("a-hl13", "a-hl8", "a-hl9", "a-t8", "a-t9", "ao-o2", "ao-o3")),
    P("כשהפונקציה מסתיימת, רק המקומי נהרס: <code>-loc</code>. הסטטי נשאר בחיים.",
      say=f"כשהפונקציה מסתיימת, רק המקומי נהרס: {MI} {LOC}. הסטטי נשאר בחיים.", do=show("ao-o4")),
    P("עכשיו בלוק פנימי, בתוך סוגריים מסולסלים. <code>in</code> נבנה, ונהרס כבר בסוגר של הבלוק.",
      say=f"עכשיו בלוק פנימי, בתוך סוגריים מסולסלים. {IN} נבנה, ונהרס כבר בסוגר של הבלוק.",
      do=hide("a-hl13", "a-hl8", "a-hl9") + show("a-hl15", "a-t15", "a-hl16", "ao-o5", "ao-o6")),
    P("קריאה שנייה ל-<code>f</code>: המקומי נבנה ונהרס שוב, אבל הסטטי לא נבנה שוב.",
      say=f"קריאה שנייה ל{L['f']}: המקומי נבנה ונהרס שוב, אבל הסטטי לא נבנה שוב.",
      do=hide("a-hl15", "a-hl16") + show("a-hl17", "a-hl8", "ao-o7", "ao-o8")),
    P("הפונקציה הראשית מדפיסה <code>end</code> ומסתיימת.", say="הפונקציה הראשית מדפיסה אֶנְד ומסתיימת.",
      do=step("a", 18, [9], [17, 8])),
    P("עכשיו נהרסים הסטטי והגלובלי. הסטטי נבנה אחרון, ולכן נהרס ראשון: <code>-st</code>, ואז <code>-g</code>.",
      say=f"עכשיו נהרסים הסטטי והגלובלי. הסטטי נבנה אחרון, ולכן נהרס ראשון: {MI} {ST}, ואז {MI} {G}.",
      do=hide("a-hl18") + show("ao-o10", "ao-o11", "a1-c"), hold=0.4),
], stage=f'<div class="cx-stack">{code1}{out1}</div>',
   panel=st.card("a1-c", "rule", "🔑 סטטי מקומי: נבנה פעם אחת, נהרס אחרי הפונקציה הראשית"))

exam = Scene("exam", "שאלה ממבחן", [
    P("שאלה ממבחן: מה מדפיסה התכנית?", do=show("e")),
    P("שימו לב: הבנאי לא מדפיס כלום. רק ההורס מדפיס את המספר. אבל כדי לדעת את סדר ההריסה, צריך את סדר הבנייה.",
      do=show("e1-c")),
    P("לפני הפונקציה הראשית נבנים הגלובליים, לפי הסדר בקובץ: <code>a3</code>, ואחריו <code>a7</code>.",
      say=f"לפני הפונקציה הראשית נבנים הגלובליים, לפי הסדר בקובץ: {L['a']} שלוש, ואחריו {L['a']} שבע.",
      do=show(f"e-hl{L3}", f"e-hl{L7}", f"e-t{L3}", f"e-t{L7}")),
    P("בפונקציה הראשית: הסטטי <code>a4</code>, והמקומי <code>a5</code>.",
      say=f"בפונקציה הראשית: הסטטי {L['a']} ארבע, והמקומי {L['a']} חמש.",
      do=hide(f"e-hl{L3}", f"e-hl{L7}") + show(f"e-hl{L4}", f"e-hl{L5}", f"e-t{L4}")),
    P("הקריאה ל-<code>f</code> בונה את הסטטי <code>a1</code> ואת המקומי <code>a2</code>.",
      say=f"הקריאה ל{L['f']} בונה את הסטטי {L['a']} אחת ואת המקומי {L['a']} שתיים.",
      do=hide(f"e-hl{L4}", f"e-hl{L5}") + show(f"e-hl{LF}", f"e-hl{L1}", f"e-hl{L2}", f"e-t{L1}")),
    P("ובסוף <code>f</code> נהרס המקומי: ההדפסה הראשונה היא שתיים.",
      say=f"ובסוף {L['f']} נהרס המקומי: ההדפסה הראשונה היא שתיים.", do=show("eo", "eo-o0")),
    P("אחר כך נבנה <code>a6</code>, ובסוף הפונקציה הראשית נהרסים המקומיים בסדר הפוך: שש, ואז חמש.",
      say=f"אחר כך נבנה {L['a']} שש, ובסוף הפונקציה הראשית נהרסים המקומיים בסדר הפוך: שש, ואז חמש.",
      do=hide(f"e-hl{LF}", f"e-hl{L1}", f"e-hl{L2}") + show(f"e-hl{L6}", "eo-o1", "eo-o2")),
    P("נשארו הסטטיים והגלובליים. סדר הבנייה שלהם היה: שלוש, שבע, ארבע, אחת.", do=hide(f"e-hl{L6}") + show("e2-c")),
    P("ההריסה הפוכה: אחת, ארבע, שבע, שלוש.", do=show("eo-o3", "eo-o4", "eo-o5", "eo-o6")),
    P("הפלט כולו: שתיים, שש, חמש, אחת, ארבע, שבע, שלוש. זו התשובה הנכונה.", do=show(f"q-ok-{KEY}")),
    P("המלכודות: לחשוב שהסטטי של הפונקציה הראשית נהרס עם המקומיים שלה, או להרוס את הגלובליים בסדר הקובץ.",
      do=show(*[f"q-x-{o}" for o in WRONG]), hold=0.5),
], stage=f'<div class="cx-stack">{code_ex}</div>',
   panel=f'<div class="qstem"><span class="qid">{Q["id"]}</span>מה מדפיסה התכנית הבאה?</div>'
         + st.options("q", OPTS) + out_ex
         + st.card("e1-c", "trap", "⚠️ רק ההורס מדפיס")
         + st.card("e2-c", "ex", "נבנו: 3, 7, 4, 1. נהרסים: 1, 4, 7, 3"))

recap = Scene("recap", "סיכום", [
    P("לסיכום: גלובלי נבנה לפני הפונקציה הראשית, לפי הסדר בקובץ.", do=show("rt-g")),
    P("מקומי נבנה כשמגיעים אליו, ונהרס בסוף הבלוק שלו.", do=show("rt-l")),
    P("סטטי מקומי נבנה פעם אחת, בפעם הראשונה שמגיעים לשורה שלו.", do=show("rt-s")),
    P("ואחרי הפונקציה הראשית, הסטטיים והגלובליים נהרסים בסדר הפוך לבנייתם. נתראה ברמה הבאה.",
      do=show("r-1"), hold=0.6),
], stage=f'<div class="cx-stack">{table('rt')}</div>',
   panel=st.card("r-1", "rule", "🔑 בסוף התכנית: הראשון שנבנה הוא האחרון שנהרס"))

VIDEO = Video("B04", "ctor_order", "גלובליים, מקומיים וסטטיים", [title, idea, ex1, exam, recap],
              bank={"23B-A-Q4": KEY})
