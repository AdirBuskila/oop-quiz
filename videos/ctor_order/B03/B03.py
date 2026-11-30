# -*- coding: utf-8 -*-
"""B03 · רשימת האתחול לא קובעת סדר — video script (build: tools/video/vid.py B03).

Source: courses/ctor_order/C03.js (lesson + goal). Exam anchor: 25S-A-Q6 (D : public B1, public B2:
`B1 B2 D ~D ~B2 ~B1`), which no guided quiz uses.
Avoided: the C03 quiz programs (P x/y with y(2), x(1); tr("b") on int members; D : B2, B1 with B1(), B2() in the
list; Base1/Base2 + M2/M1 in reverse; B(9) between m2(2) and m1(1)), all other C0x quiz programs and the C07 boss
items. Worked examples use new classes: T with three N members (declared c, a, b; listed a, b, c), and
Both : Right, Left where only Left is named in the init list.
Every output is compiled and run with clang++ (w_code.run, cached in videos/cpp_cache/).
"""
from vid import P, Scene, Video, show, hide, BANK
import re
import stage as st
import w_code as cx
import w_ctor_order as co
from w_code import LET as L

TL = "טילדה"

# ---------------------------------------------------------------- example 1: three members, the list in another order
SRC1 = """struct N {
    int v;
    N(int v) : v(v) { cout << "N" << v << " "; }
};
struct T {
    N c;
    N a;
    N b;
    T() : a(1), b(2), c(3) { cout << "T "; }
};
int main() {
    T t;
}"""
OUT1 = cx.run(SRC1).split()
assert OUT1 == ["N3", "N1", "N2", "T"]

# ---------------------------------------------------------------- example 2: two bases, only one named in the list
SRC2 = """struct Left  { Left(int k) { cout << "L" << k << " "; }  ~Left()  { cout << "~L "; } };
struct Right { Right()      { cout << "R "; }                ~Right() { cout << "~R "; } };
struct Both : Right, Left {
    Both() : Left(1) { cout << "Both "; }
    ~Both() { cout << "~Both "; }
};
int main() {
    Both x;
}"""
OUT2 = cx.run(SRC2).split()
assert OUT2 == ["R", "L1", "Both", "~Both", "~L", "~R"]
# swapping the inheritance list swaps the order: the list decides, not the init list
assert cx.run(SRC2.replace("struct Both : Right, Left {", "struct Both : Left, Right {")).split() == \
    ["L1", "R", "Both", "~Both", "~R", "~L"]

# ---------------------------------------------------------------- exam 25S-A-Q6
Q = BANK["25S-A-Q6"]
EX = re.search(r"```cpp\n(.*?)\n```", Q["question"], re.S).group(1)
EXOUT = cx.run(EX)
assert EXOUT == "B1 B2 D ~D ~B2 ~B1"
OPTS = [(o["id"], co.md(o["value"])) for o in Q["options"]]
KEY = next(o["id"] for o in Q["options"] if o["value"].strip("`") == EXOUT)
assert KEY == Q["correctId"] == "b"
SAME = next(o["id"] for o in Q["options"] if o["value"].strip("`") == "B1 B2 D ~B1 ~B2 ~D")
DFIRST = next(o["id"] for o in Q["options"] if o["value"].strip("`").startswith("D "))
EXL = EX.split("\n")
LD = EXL.index("class D : public B1, public B2 {") + 1
LMAIN = EXL.index("    D d;") + 1
LEND = len(EXL)
# an init list in the opposite order changes nothing
assert cx.run(EX.replace("    D() {", "    D() : B2(), B1() {")) == EXOUT

# ---------------------------------------------------------------- stage pieces
code1 = cx.code("a", SRC1, tags={6: ("1", "none"), 7: ("2", "none"), 8: ("3", "none")}, size=28)
out1 = cx.outstrip("ao", OUT1)
code2 = cx.code("b", SRC2, tags={3: ("Right ואז Left", "ctor"), 8: "ctor"}, size=24)
out2 = cx.outstrip("bo", OUT2)
code_ex = cx.code("e", EX, tags={LD: ("B1 ואז B2", "ctor"), LMAIN: "ctor", LEND: "dtor"}, size=22)
out_ex = cx.outstrip("eo", EXOUT.split())

RT, LF, BOTH = "רַייט", "לֶפְט", "בּוֹת'"
B1, B2 = f"{L['b']} אחת", f"{L['b']} שתיים"

# ---------------------------------------------------------------- scenes
title = Scene("title", "", [
    P("בסרטון הזה נלמד מי קובע את סדר הבנייה: רשימת האתחול, או ההצהרות במחלקה."),
    P("נראה גם מה קורה כשלמחלקה יש שני אבות."),
    P("ובסוף נפתור שאלה אמיתית ממבחן.", hold=0.4),
], stage='<div class="kicker">B03 · סדר בנייה והריסה</div><h1>רשימת האתחול לא קובעת סדר</h1>'
         '<p>לדעת שהסדר נקבע לפי ההצהרות ולא לפי רשימת האתחול, גם בירושה מרובה.</p>', layout="title")

idea = Scene("idea", "הרעיון", [
    P("ברשימת האתחול אפשר לכתוב את האבות ואת השדות בכל סדר שרוצים.", do=show("i-1")),
    P("אבל הקומפיילר לא בונה לפי הסדר הזה. הסדר קבוע מראש, ונקבע במקום אחר.", do=show("i-2")),
    P("האבות נבנים לפי הסדר שבו הם כתובים ברשימת הירושה, אחרי הנקודתיים בשורת המחלקה.", do=show("i-3")),
    P("והשדות נבנים לפי הסדר שבו הם מוצהרים בגוף המחלקה.", do=show("i-4")),
    P("רשימת האתחול קובעת רק איזה בנאי ייקרא, ועם אילו ארגומנטים. לא מתי.", do=show("i-5"), hold=0.4),
], stage=st.card("i-1", "ex", "<code>D() : m2(), m1(), B2(), B1()</code> אפשר לכתוב בכל סדר")
         + st.card("i-2", "trap", "⚠️ הסדר שכתבתם ברשימת האתחול לא משנה כלום"),
   panel=st.card("i-3", "rule", "🔑 אבות: לפי <b>רשימת הירושה</b>")
         + st.card("i-4", "rule", "🔑 שדות: לפי <b>סדר ההצהרה</b>")
         + st.card("i-5", "rule", "🔑 רשימת האתחול: <b>איזה</b> בנאי, לא <b>מתי</b>"))

ex1 = Scene("ex1", "שדות לפי ההצהרה", [
    P("במחלקה <code>T</code> שלושה שדות מסוג <code>N</code>, שהבנאי שלו מדפיס את המספר שקיבל.",
      say=f"במחלקה {L['t']} שלושה שדות מהמחלקה {L['n']}, שהבנאי שלה מדפיס את המספר שקיבל.", do=show("a", "ao")),
    P("ברשימת האתחול כתוב <code>a</code>, אחריו <code>b</code>, ובסוף <code>c</code>.",
      say=f"ברשימת האתחול כתוב {L['a']}, אחריו {L['b']}, ובסוף {L['c']}.", do=show("a-hl9")),
    P("אבל בגוף המחלקה <code>c</code> מוצהר ראשון, אחריו <code>a</code>, ואז <code>b</code>.",
      say=f"אבל בגוף המחלקה {L['c']} מוצהר ראשון, אחריו {L['a']}, ואז {L['b']}.",
      do=hide("a-hl9") + show("a-hl6", "a-hl7", "a-hl8", "a-t6", "a-t7", "a-t8")),
    P("ההצהרה קובעת. לכן <code>c</code> נבנה ראשון, עם שלוש: <code>N3</code>.",
      say=f"ההצהרה קובעת. לכן {L['c']} נבנה ראשון, עם שלוש. מודפס {L['n']} שלוש.", do=show("ao-o0")),
    P("אחריו <code>a</code> עם אחת, ו-<code>b</code> עם שתיים.",
      say=f"אחריו {L['a']} עם אחת, ו{L['b']} עם שתיים.", do=show("ao-o1", "ao-o2")),
    P("ורק אחרי כל השדות, גוף הבנאי מדפיס <code>T</code>.", say=f"ורק אחרי כל השדות, גוף הבנאי מדפיס {L['t']}.",
      do=hide("a-hl6", "a-hl7", "a-hl8") + show("a-hl9", "ao-o3")),
    P("כל שדה קיבל את המספר שלו מרשימת האתחול. רק הזמן נקבע לפי ההצהרה.", do=hide("a-hl9") + show("a1-c"), hold=0.4),
], stage=f'<div class="cx-stack">{code1}{out1}</div>',
   panel=st.card("a1-c", "rule", "🔑 הארגומנט מהרשימה, התור מההצהרה"))

ex2 = Scene("ex2", "שני אבות", [
    P("עכשיו מחלקה עם שני אבות: <code>Both</code> יורשת מ-<code>Right</code> ומ-<code>Left</code>, בסדר הזה.",
      say=f"עכשיו מחלקה עם שני אבות: {BOTH} יורשת מ{RT} ומ{LF}, בסדר הזה.", do=show("b", "bo", "b-hl3", "b-t3")),
    P("ברשימת האתחול מופיע רק <code>Left</code>, כי הבנאי שלו צריך מספר.",
      say=f"ברשימת האתחול מופיע רק {LF}, כי הבנאי שלו צריך מספר.", do=hide("b-hl3") + show("b-hl4")),
    P("מי שקורא רק את רשימת האתחול יחשוב ש-<code>Left</code> נבנה ראשון. זו המלכודת.",
      say=f"מי שקורא רק את רשימת האתחול יחשוב ש{LF} נבנה ראשון. זו המלכודת.", do=show("b1-c")),
    P("אבל ברשימת הירושה <code>Right</code> כתוב ראשון, ולכן הוא נבנה ראשון, בבנאי הריק שלו: <code>R</code>.",
      say=f"אבל ברשימת הירושה {RT} כתוב ראשון, ולכן הוא נבנה ראשון, בבנאי הריק שלו. מודפס {L['r']}.",
      do=hide("b-hl4") + show("b-hl3", "b-hl8", "b-t8", "bo-o0")),
    P("אחריו <code>Left</code>, עם האחת מרשימת האתחול, ואז גוף הבנאי.",
      say=f"אחריו {LF}, עם האחת מרשימת האתחול, ואז גוף הבנאי.", do=show("bo-o1", "bo-o2")),
    P("וההריסה הפוכה בדיוק: גוף ההורס, אחריו <code>Left</code>, ובסוף <code>Right</code>.",
      say=f"וההריסה הפוכה בדיוק: גוף ההורס, אחריו {LF}, ובסוף {RT}.", do=hide("b-hl3", "b-hl8") + show("bo-o3", "bo-o4", "bo-o5")),
    P("ואם נחליף את הסדר ברשימת הירושה, גם הפלט יתחלף. היא, ורק היא, קובעת.", do=show("b2-c"), hold=0.4),
], stage=f'<div class="cx-stack">{code2}{out2}</div>',
   panel=st.card("b1-c", "trap", "⚠️ <code>Left</code> ראשון ברשימת האתחול, אבל לא ראשון בבנייה")
         + st.card("b2-c", "rule", "🔑 אבות נבנים לפי רשימת הירושה"))

exam = Scene("exam", "שאלה ממבחן", [
    P("שאלה ממבחן: מהו הפלט של התכנית?", do=show("e")),
    P("<code>D</code> יורשת משני אבות: <code>B1</code> ואחריו <code>B2</code>.",
      say=f"{L['d']} יורשת משני אבות: {B1}, ואחריו {B2}.", do=show(f"e-hl{LD}", f"e-t{LD}")),
    P("<code>D d;</code> קודם האבות, לפי רשימת הירושה: <code>B1</code>, ואז <code>B2</code>.",
      say=f"השורה {L['d']} {L['d']}: קודם האבות, לפי רשימת הירושה: {B1}, ואז {B2}.",
      do=hide(f"e-hl{LD}") + show(f"e-hl{LMAIN}", f"e-t{LMAIN}", "eo", "eo-o0", "eo-o1")),
    P("ורק אחריהם גוף הבנאי של <code>D</code>.", say=f"ורק אחריהם גוף הבנאי של {L['d']}.", do=show("eo-o2")),
    P("בסוף הפונקציה הראשית, ההריסה הפוכה: <code>~D</code>, אחריו <code>~B2</code>, ובסוף <code>~B1</code>.",
      say=f"בסוף הפונקציה הראשית, ההריסה הפוכה: {TL} {L['d']}, אחריו {TL} {B2}, ובסוף {TL} {B1}.",
      do=hide(f"e-hl{LMAIN}") + show(f"e-hl{LEND}", f"e-t{LEND}", "eo-o3", "eo-o4", "eo-o5")),
    P("זו התשובה הנכונה.", do=show(f"q-ok-{KEY}")),
    P("התשובה שמתחילה ב-<code>D</code> בונה את הנגזרת לפני האבות.",
      say=f"התשובה שמתחילה ב{L['d']} בונה את הנגזרת לפני האבות.", do=show(f"q-x-{DFIRST}")),
    P("התשובה שהורסת את <code>B1</code> לפני <code>B2</code> הורסת באותו סדר שבנתה, במקום בסדר הפוך.",
      say=f"התשובה שהורסת את {B1} לפני {B2} הורסת באותו סדר שבנתה, במקום בסדר הפוך.", do=show(f"q-x-{SAME}")),
    P("והאחרונה מכניסה את גוף הבנאי בין שני האבות, אבל הגוף רץ רק אחרי כל האבות.",
      do=show(*[f"q-x-{o}" for o, _ in OPTS if o not in (KEY, SAME, DFIRST)])),
    P("ואילו הוספנו לבנאי רשימת אתחול עם <code>B2</code> לפני <code>B1</code>, הפלט היה נשאר אותו פלט.",
      say=f"ואילו הוספנו לבנאי רשימת אתחול עם {B2} לפני {B1}, הפלט היה נשאר אותו פלט.",
      do=hide(f"e-hl{LEND}") + show("e1-c"), hold=0.5),
], stage=f'<div class="cx-stack">{code_ex}</div>',
   panel=f'<div class="qstem"><span class="qid">{Q["id"]}</span>מהו הפלט של התכנית הבאה?</div>'
         + st.options("q", OPTS) + out_ex
         + st.card("e1-c", "ex", "<code>D() : B2(), B1()</code> לא היה משנה את הפלט"))

recap = Scene("recap", "סיכום", [
    P("לסיכום: אבות נבנים לפי רשימת הירושה.", do=show("r-1")),
    P("שדות נבנים לפי סדר ההצהרה בגוף המחלקה.", do=show("r-2")),
    P("רשימת האתחול בוחרת בנאים וארגומנטים, אבל לא משנה את הסדר.", do=show("r-3")),
    P("וההריסה, כמו תמיד, היא ההפך המדויק של הבנייה. נתראה ברמה הבאה.", do=show("r-4"), hold=0.6),
], stage=f'<div class="cx-stack">{cx.code("rc", SRC2, size=24)}</div>',
   panel=st.card("r-1", "rule", "🔑 אבות: לפי רשימת הירושה")
         + st.card("r-2", "rule", "🔑 שדות: לפי סדר ההצהרה")
         + st.card("r-3", "trap", "⚠️ רשימת האתחול לא קובעת סדר")
         + st.card("r-4", "rule", "🔑 הריסה: ההפך המדויק"))

VIDEO = Video("B03", "ctor_order", "רשימת האתחול לא קובעת סדר", [title, idea, ex1, ex2, exam, recap],
              bank={"25S-A-Q6": KEY})
