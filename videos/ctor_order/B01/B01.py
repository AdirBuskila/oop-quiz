# -*- coding: utf-8 -*-
"""B01 · האב נבנה לפני הנגזרת — video script (build: tools/video/vid.py B01).

Source: courses/ctor_order/C01.js (lesson + goal). Exam anchor: 23B-A-Q14 (B <- C <- D with destructors only:
`D dtor; C dtor; B dtor;`), which no guided quiz uses.
Changed from VIDEO_PLAN on purpose: the planned anchor 25S-A-Q5 (B* b = new D; delete b; with a virtual ~B) is the
same program as the C06-Q1 quiz item, so solving it on screen would answer that quiz; 23B-A-Q14 moved here from B07.
Avoided: every C01..C06 quiz program (A/B/C chains, B(int x) with the default A(), A(7) in the init list, the
compile error without A()) and the C07 boss items. Worked examples use new classes X <- Y <- Z with two locals, and
V/W where the init list picks V(int) in one constructor and the other constructor falls back to V().
Every output is compiled and run with clang++ (w_code.run, cached in videos/cpp_cache/).
"""
from vid import P, Scene, Video, show, hide, BANK
import re
import stage as st
import w_code as cx
import w_ctor_order as co
from w_code import LET as L

X, Y, Z = L["x"], L["y"], L["z"]
TL = "טילדה"

# ---------------------------------------------------------------- example 1: a chain and two locals
SRC1 = """struct X { X() { cout << "X "; }  ~X() { cout << "~X "; } };
struct Y : X { Y() { cout << "Y "; }  ~Y() { cout << "~Y "; } };
struct Z : Y { Z() { cout << "Z "; }  ~Z() { cout << "~Z "; } };
int main() {
    Y y;
    Z z;
    cout << "| ";
}"""
OUT1 = cx.run(SRC1).split()
assert OUT1 == ["X", "Y", "X", "Y", "Z", "|", "~Z", "~Y", "~X", "~Y", "~X"]
CLS1 = "\n".join(SRC1.split("\n")[:3]) + "\n"
assert cx.run(CLS1 + "int main() { Y y; cout << \"| \"; }").split() == ["X", "Y", "|", "~Y", "~X"]
assert cx.run(CLS1 + "int main() { Z z; cout << \"| \"; }").split() == ["X", "Y", "Z", "|", "~Z", "~Y", "~X"]

# ---------------------------------------------------------------- example 2: which constructor of the base
SRC2 = """struct V {
    V()      { cout << "V0 "; }
    V(int k) { cout << "V" << k << " "; }
};
struct W : V {
    W(int k) : V(k + 1) { cout << "W" << k << " "; }
    W(int a, int b)     { cout << "W" << a + b << " "; }
};
int main() {
    W p(3);
    W q(1, 2);
}"""
OUT2 = cx.run(SRC2).split()
assert OUT2 == ["V4", "W3", "V0", "W3"]
NO_DEFAULT = SRC2.replace('    V()      { cout << "V0 "; }\n', "")
assert not cx.compiles(NO_DEFAULT)                                       # W(int, int) needs V()
assert cx.compiles(NO_DEFAULT.replace("W(int a, int b)     {", "W(int a, int b) : V(a) {"))

# ---------------------------------------------------------------- exam 23B-A-Q14
Q = BANK["23B-A-Q14"]
EX = re.search(r"```cpp\n(.*?)\n```", Q["question"], re.S).group(1)
EXOUT = cx.run(EX)
assert EXOUT == "D dtor; C dtor; B dtor;"
OPTS = [(o["id"], co.md(o["value"])) for o in Q["options"]]
KEY = next(o["id"] for o in Q["options"] if o["value"].strip() == EXOUT)
assert KEY == Q["correctId"] == "d"
REV = next(o["id"] for o in Q["options"] if o["value"].strip() == "B dtor; C dtor; D dtor;")
# the constructors the compiler wrote do run, top down: give them prints to see it
SPY = (EX.replace("class B {\npublic:\n", "class B {\npublic:\n    B() { cout << \"b \"; }\n")
         .replace("class C:public B{\npublic:\n", "class C:public B{\npublic:\n    C() { cout << \"c \"; }\n")
         .replace("class D :public C {\npublic:\n", "class D :public C {\npublic:\n    D() { cout << \"d \"; }\n"))
assert cx.run(SPY) == "b c d D dtor; C dtor; B dtor;"
EXL = EX.split("\n")
LB, LC, LD = (EXL.index(s) + 1 for s in ("class B {", "class C:public B{", "class D :public C {"))
LMAIN = EXL.index("    D d;") + 1
LEND = EXL.index("}", LMAIN) + 1

# ---------------------------------------------------------------- stage pieces
lay = co.layers("y", [(f"החלק של <code>X</code>", "base"), (f"החלק של <code>Y</code>", "base"),
                      (f"החלק של <code>Z</code>", "body")], badges=["1", "2", "3"], width=600, size=34)
code1 = cx.code("a", SRC1, tags={5: "ctor", 6: "ctor", 8: "dtor"}, size=26)
out1 = cx.outstrip("ao", OUT1)
code2 = cx.code("b", SRC2, tags={6: ("בוחר V(int)", "ctor"), 7: ("V() מעצמו", "none")}, size=27)
out2 = cx.outstrip("bo", OUT2)
code_ex = cx.code("e", EX, tags={LMAIN: "ctor", LEND: "dtor"}, size=24)


def step(pfx, line, toks, prev=None, tag=True):
    return ((hide(f"{pfx}-hl{prev}") if prev else []) + show(f"{pfx}-hl{line}") + (show(f"{pfx}-t{line}") if tag else [])
            + show(*[f"{pfx}o-o{k}" for k in toks]))


# ---------------------------------------------------------------- scenes
title = Scene("title", "", [
    P("בסרטון הזה נלמד באיזה סדר נבנים ונהרסים אובייקטים כשיש ירושה."),
    P("נראה למה האב תמיד נבנה ראשון, ולמה ההריסה היא תמונת מראה של הבנייה."),
    P("ובסוף נפתור שאלה אמיתית ממבחן.", hold=0.4),
], stage='<div class="kicker">B01 · סדר בנייה והריסה</div><h1>האב נבנה לפני הנגזרת</h1>'
         '<p>לכתוב בסדר הנכון את ההדפסות של בנאים והורסים במחלקה ובמחלקת האב שלה.</p>', layout="title")

idea = Scene("idea", "הרעיון", [
    P("אובייקט של מחלקה נגזרת בנוי משכבות: בתוכו יש חלק של מחלקת האב, ועליו נוסף החלק של הנגזרת.", do=show("y")),
    P("נניח ש-<code>Z</code> יורשת מ-<code>Y</code>, ו-<code>Y</code> יורשת מ-<code>X</code>.",
      say=f"נניח ש{Z} יורשת מ{Y}, ו{Y} יורשת מ{X}.", do=show("y-r0", "y-r1", "y-r2")),
    P("הבנאי של הנגזרת רשאי להשתמש בחלק של האב, ולכן החלק הזה חייב להיות מוכן לפני שגוף הבנאי שלה רץ."),
    P("לכן בונים מהשורש: קודם <code>X</code>,", say=f"לכן בונים מהשורש: קודם {X},", do=show("y-n0")),
    P("אחריו <code>Y</code>, ורק בסוף <code>Z</code>.", say=f"אחריו {Y}, ורק בסוף {Z}.", do=show("y-n1", "y-n2", "i-r1")),
    P("בהריסה הסדר הפוך. ההורס של <code>Z</code> רץ ראשון, כשכל החלקים עוד קיימים.",
      say=f"בהריסה הסדר הפוך. ההורס של {Z} רץ ראשון, כשכל החלקים עוד קיימים.", do=show("y-x2")),
    P("אחריו ההורס של <code>Y</code>, ולבסוף ההורס של <code>X</code>.",
      say=f"אחריו ההורס של {Y}, ולבסוף ההורס של {X}.", do=show("y-x1", "y-x0")),
    P("כך אף חלק לא נהרס בזמן שחלק אחר עוד יכול להשתמש בו.", do=show("i-r2"), hold=0.4),
], stage=f'<div class="cx-stack">{lay}</div>',
   panel=st.card("i-r1", "rule", "🔑 <b>בנייה:</b> מהאב אל הנגזרת")
         + st.card("i-r2", "rule", "🔑 <b>הריסה:</b> מהנגזרת אל האב, ההפך המדויק"))

ex1 = Scene("ex1", "שרשרת ושני אובייקטים", [
    P("נבדוק את זה על תכנית. שלוש המחלקות מדפיסות את שמן בבנאי, ועם טילדה לפניו בהורס.", do=show("a", "ao")),
    P("<code>Y y;</code> כדי לבנות <code>Y</code>, קודם נבנה האב <code>X</code>, ורק אז <code>Y</code>.",
      say=f"השורה {Y} {Y}: כדי לבנות {Y}, קודם נבנה האב {X}, ורק אז {Y}.", do=step("a", 5, [0, 1])),
    P("<code>Z z;</code> כאן השרשרת ארוכה יותר: <code>X</code>, <code>Y</code>, ובסוף <code>Z</code>.",
      say=f"השורה {Z} {Z}: כאן השרשרת ארוכה יותר. {X}, {Y}, ובסוף {Z}.", do=step("a", 6, [2, 3, 4], 5)),
    P("שימו לב: <code>X</code> ו-<code>Y</code> מודפסים פעמיים, כי כל אובייקט מכיל עותק משלו של החלקים האלה.",
      say=f"שימו לב: {X} ו{Y} מודפסים פעמיים, כי כל אובייקט מכיל עותק משלו של החלקים האלה.", do=show("a1-c")),
    P("אחר כך מודפס הקו האנכי.", do=step("a", 7, [5], 6, tag=False)),
    P("בסוף הפונקציה הראשית נהרסים שני האובייקטים, והאחרון שנבנה נהרס ראשון.", do=hide("a-hl7") + show("a-hl8", "a-t8")),
    P("לכן <code>z</code> נהרס קודם, מלמטה למעלה: <code>~Z ~Y ~X</code>.",
      say=f"לכן {Z} נהרס קודם, מלמטה למעלה: {TL} {Z}, {TL} {Y}, {TL} {X}.", do=show("ao-o6", "ao-o7", "ao-o8")),
    P("ורק אחריו <code>y</code>: <code>~Y ~X</code>.", say=f"ורק אחריו {Y}: {TL} {Y}, {TL} {X}.",
      do=show("ao-o9", "ao-o10")),
    P("שני כללים עבדו כאן יחד: בתוך אובייקט האב קודם לנגזרת, ובין אובייקטים האחרון שנבנה נהרס ראשון.",
      do=show("a2-c"), hold=0.4),
], stage=f'<div class="cx-stack">{code1}{out1}</div>',
   panel=st.card("a1-c", "ex", "כל אובייקט בונה מחדש את כל השרשרת שלו")
         + st.card("a2-c", "rule", "🔑 בין אובייקטים מקומיים: האחרון שנבנה, הראשון שנהרס"))

ex2 = Scene("ex2", "איזה בנאי של האב?", [
    P("עוד שאלה: לאב יכולים להיות כמה בנאים. איזה מהם נקרא?", do=show("b", "bo")),
    P("ל-<code>V</code> יש בנאי ריק, שמדפיס <code>V0</code>, ובנאי שמקבל מספר.",
      say=f"ל{L['v']} יש בנאי ריק, שמדפיס {L['v']} אפס, ובנאי שמקבל מספר.", do=show("b-hl2", "b-hl3")),
    P("הבנאי הראשון של <code>W</code> כותב ברשימת האתחול <code>V(k + 1)</code>. כך בוחרים בנאי של האב.",
      say=f"הבנאי הראשון של {L['w']} כותב ברשימת האתחול: {L['v']}, ובסוגריים {L['k']} ועוד אחת. כך בוחרים בנאי של האב.",
      do=hide("b-hl2", "b-hl3") + show("b-hl6", "b-t6")),
    P("<code>W p(3);</code> האב נבנה ראשון, עם ארבע: <code>V4</code>. אחריו גוף הבנאי: <code>W3</code>.",
      say=f"השורה {L['w']} {L['p']} של שלוש: האב נבנה ראשון, עם ארבע, ומודפס {L['v']} ארבע. אחריו גוף הבנאי: {L['w']} שלוש.",
      do=show("b-hl10", "bo-o0", "bo-o1")),
    P("הבנאי השני מקבל שני מספרים, אבל לא כותב דבר ברשימת האתחול.",
      do=hide("b-hl6", "b-hl10") + show("b-hl7", "b-t7")),
    P("במקרה כזה נקרא הבנאי הריק של האב. הפרמטרים של הנגזרת לא עוברים אליו מעצמם.", do=show("b1-c")),
    P("לכן <code>W q(1, 2);</code> מדפיס <code>V0</code>, ורק אחר כך <code>W3</code>.",
      say=f"לכן השורה {L['w']} {L['q']} של אחת ושתיים מדפיסה {L['v']} אפס, ורק אחר כך {L['w']} שלוש.",
      do=show("b-hl11", "bo-o2", "bo-o3")),
    P("ואם ל-<code>V</code> לא היה בנאי ריק, הבנאי השני לא היה מתקמפל, כי אין בנאי של האב לקרוא לו.",
      say=f"ואם ל{L['v']} לא היה בנאי ריק, הבנאי השני לא היה מתקמפל, כי אין בנאי של האב לקרוא לו.",
      do=hide("b-hl11") + show("b2-c"), hold=0.4),
], stage=f'<div class="cx-stack">{code2}{out2}</div>',
   panel=st.card("b1-c", "rule", "🔑 אין קריאה ברשימת האתחול? נקרא הבנאי הריק של האב")
         + st.card("b2-c", "trap", "⚠️ אין לאב בנאי ריק? חייבים לבחור בנאי שלו ברשימת האתחול"))

exam = Scene("exam", "שאלה ממבחן", [
    P("שאלה ממבחן: מה מדפיסה התכנית הזאת?", do=show("e")),
    P("שלוש מחלקות בשרשרת: <code>D</code> יורשת מ-<code>C</code>, ו-<code>C</code> יורשת מ-<code>B</code>.",
      say=f"שלוש מחלקות בשרשרת: {L['d']} יורשת מ{L['c']}, ו{L['c']} יורשת מ{L['b']}.",
      do=show(f"e-hl{LB}", f"e-hl{LC}", f"e-hl{LD}")),
    P("ובכל מחלקה כתוב רק הורס. אין אף בנאי."),
    P("<code>D d;</code> בונה את האובייקט. את הבנאים כתב הקומפיילר, והם רצים בסדר <code>B C D</code>.",
      say=f"השורה {L['d']} {L['d']} בונה את האובייקט. את הבנאים כתב הקומפיילר, והם רצים בסדר {L['b']}, {L['c']}, {L['d']}.",
      do=hide(f"e-hl{LB}", f"e-hl{LC}", f"e-hl{LD}") + show(f"e-hl{LMAIN}", f"e-t{LMAIN}")),
    P("אבל הם לא מדפיסים כלום, ולכן כל הפלט יגיע מההריסה.", do=show("e1-c")),
    P("בסוף הפונקציה הראשית <code>d</code> נהרס, מהנגזרת אל האב: <code>D</code>, אחריו <code>C</code>, ובסוף <code>B</code>.",
      say=f"בסוף הפונקציה הראשית {L['d']} נהרס, מהנגזרת אל האב: קודם {L['d']}, אחריו {L['c']}, ובסוף {L['b']}.",
      do=hide(f"e-hl{LMAIN}") + show(f"e-hl{LEND}", f"e-t{LEND}")),
    P("ההורסים של האבות רצים לבד, בלי שמישהו קורא להם. התשובה: שלוש הדפסות, מ-<code>D</code> ועד <code>B</code>.",
      say=f"ההורסים של האבות רצים לבד, בלי שמישהו קורא להם. התשובה: שלוש הדפסות, מ{L['d']} ועד {L['b']}.",
      do=show(f"q-ok-{KEY}")),
    P("התשובה שמתחילה ב-<code>B</code> היא סדר הבנייה, לא סדר ההריסה.",
      say=f"התשובה שמתחילה ב{L['b']} היא סדר הבנייה, לא סדר ההריסה.", do=show(f"q-x-{REV}")),
    P("והתשובות עם הדפסה אחת שוכחות שהריסה של נגזרת הורסת גם את כל האבות שלה.",
      do=show(*[f"q-x-{o}" for o, _ in OPTS if o not in (KEY, REV)]), hold=0.5),
], stage=f'<div class="cx-stack">{code_ex}</div>',
   panel=f'<div class="qstem"><span class="qid">{Q["id"]}</span>מה מדפיסה התכנית הבאה?</div>'
         + st.options("q", OPTS) + st.card("e1-c", "trap", "⚠️ בנאי שהקומפיילר כתב רץ, אבל לא מדפיס"))

recap = Scene("recap", "סיכום", [
    P("לסיכום: אובייקט של נגזרת נבנה מהאב אל הנגזרת.", do=show("r-1")),
    P("ההריסה היא ההפך המדויק: מהנגזרת אל האב, וההורסים של האבות רצים מעצמם.", do=show("r-2")),
    P("בין כמה אובייקטים מקומיים, האחרון שנבנה נהרס ראשון.", do=show("r-3")),
    P("ובלי בחירה ברשימת האתחול נקרא הבנאי הריק של האב. נתראה ברמה הבאה.", do=show("r-4"), hold=0.6),
], stage=f'<div class="cx-stack">{co.layers("r", [("החלק של <code>X</code>", "base"), ("החלק של <code>Y</code>", "base"), ("החלק של <code>Z</code>", "body")], badges=["1", "2", "3"], width=600, size=34, shown=True)}</div>',
   panel=st.card("r-1", "rule", "🔑 בנייה: אב ואז נגזרת")
         + st.card("r-2", "rule", "🔑 הריסה: נגזרת ואז אב")
         + st.card("r-3", "rule", "🔑 מקומיים: האחרון שנבנה נהרס ראשון")
         + st.card("r-4", "trap", "⚠️ אין בחירה ברשימת האתחול? נקרא הבנאי הריק של האב"))

VIDEO = Video("B01", "ctor_order", "האב נבנה לפני הנגזרת", [title, idea, ex1, ex2, exam, recap],
              bank={"23B-A-Q14": KEY})
