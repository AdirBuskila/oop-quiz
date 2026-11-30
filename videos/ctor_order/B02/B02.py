# -*- coding: utf-8 -*-
"""B02 · שדות שהם אובייקטים — video script (build: tools/video/vid.py B02).

Source: courses/ctor_order/C02.js (lesson + goal). Exam anchor: 22S-B-Q8 (B : A with a member C c, a global B b and
two locals: `eacebeacCABCA`), which no guided quiz uses.
Changed from VIDEO_PLAN on purpose: the planned anchor 19A-A-Q13 (acbBCA) has no member objects at all (globals and
locals only, the B04 topic); 22S-B-Q8 is the exam item about a base plus a member, so it moved here from B07.
Avoided: the C02 quiz programs (M1/M2 members, B + M, a member of a derived class C { B b; }, Q q; D d;, M(int)
without an init list), all other C0x quiz programs and the C07 boss items. Worked examples use new classes:
K base with members S s; R r; declared out of alphabetical order, and Box with a member L that needs L(int).
Every output is compiled and run with clang++ (w_code.run, cached in videos/cpp_cache/).
"""
from vid import P, Scene, Video, show, hide, BANK
import re
import stage as st
import w_code as cx
import w_ctor_order as co
from w_code import LET as L

TL = "טילדה"

# ---------------------------------------------------------------- example 1: base, two members, body
SRC1 = """struct K { K() { cout << "K "; }  ~K() { cout << "~K "; } };
struct S { S() { cout << "S "; }  ~S() { cout << "~S "; } };
struct R { R() { cout << "R "; }  ~R() { cout << "~R "; } };
struct D : K {
    S s;
    R r;
    D()  { cout << "D "; }
    ~D() { cout << "~D "; }
};
int main() {
    D d;
}"""
OUT1 = cx.run(SRC1).split()
assert OUT1 == ["K", "S", "R", "D", "~D", "~R", "~S", "~K"]

# ---------------------------------------------------------------- example 2: a member that needs an argument
SRC2 = """struct L {
    int v;
    L(int v) : v(v) { cout << "L" << v << " "; }
    ~L() { cout << "~L" << v << " "; }
};
struct Box {
    L a;
    Box() : a(7) { cout << "Box "; }
    ~Box() { cout << "~Box "; }
};
int main() {
    Box x;
    cout << "| ";
}"""
OUT2 = cx.run(SRC2).split()
assert OUT2 == ["L7", "Box", "|", "~Box", "~L7"]
assert not cx.compiles(SRC2.replace("Box() : a(7) {", "Box() {"))          # L has no L(): a must be in the list

# ---------------------------------------------------------------- exam 22S-B-Q8
Q = BANK["22S-B-Q8"]
EX = re.search(r"```cpp\n(.*?)\n```", Q["question"], re.S).group(1)
EXOUT = cx.run(EX)
assert EXOUT == "eacebeacCABCA"
TOKS = ["ea", "c", "eb", "ea", "c", "C", "A", "B", "C", "A"]
assert "".join(TOKS) == EXOUT
SPACED = re.sub(r'cout << "(\w+)"', r'cout << "\1 "', EX)                  # same program, a space after each print
assert cx.run(SPACED).split() == TOKS
OPTS = [(o["id"], co.md(o["value"])) for o in Q["options"]]
KEY = next(o["id"] for o in Q["options"] if o["value"].strip() == EXOUT)
assert KEY == Q["correctId"] == "c"
NOCOMP = next(o["id"] for o in Q["options"] if "קומפילציה" in o["value"])
# the member C c of B and the local C c of main are different objects: only the global's members print C at the end
assert cx.run(SPACED.replace("    A a;\n    C c;\n", "")).split() == ["ea", "c", "eb", "B", "C", "A"]
EXL = EX.split("\n")
LG = EXL.index("B b;") + 1
LA = EXL.index("    A a;") + 1
LC = LA + 1
LRET = EXL.index("    return 0;") + 1
LEND = LRET + 1
LMEM = EXL.index("    C c;") + 1                     # the member inside B (first "    C c;")
LBODY = EXL.index("    B() {") + 1

# ---------------------------------------------------------------- stage pieces
lay = co.layers("y", [("האב <code>K</code>", "base"), ("השדה <code>s</code>", "member"),
                      ("השדה <code>r</code>", "member"), ("גוף הבנאי של <code>D</code>", "body")],
                badges=["1", "2", "3", "4"], width=600, size=32)
code1 = cx.code("a", SRC1, tags={5: ("שדה 1", "none"), 6: ("שדה 2", "none"), 11: "ctor", 12: "dtor"}, size=27)
out1 = cx.outstrip("ao", OUT1)
code2 = cx.code("b", SRC2, tags={8: ("בוחר L(int)", "ctor")}, size=27)
out2 = cx.outstrip("bo", OUT2)
code_ex = cx.code("e", EX, tags={LG: ("גלובלי", "ctor"), LA: "ctor", LC: "ctor", LEND: "dtor"}, size=22)
out_ex = cx.outstrip("eo", TOKS)

S, R, K, D = L["s"], L["r"], L["k"], L["d"]
LO = {"e": "אִי", "a": "אֵיי", "b": "בִּי", "c": "סִי"}


def tok(t):
    """spoken form of an exam token: ea -> אִי אֵיי, C -> סִי גדולה"""
    if t.isupper():
        return f"{LO[t.lower()]} גדולה"
    return " ".join(LO[ch] for ch in t)


# ---------------------------------------------------------------- scenes
title = Scene("title", "", [
    P("בסרטון הזה נלמד מה קורה כשבמחלקה יש גם אב, וגם שדות שהם אובייקטים."),
    P("נראה מי נבנה ראשון, האב, השדות או גוף הבנאי, ובאיזה סדר הכול נהרס."),
    P("ובסוף נפתור שאלה אמיתית ממבחן.", hold=0.4),
], stage='<div class="kicker">B02 · סדר בנייה והריסה</div><h1>שדות שהם אובייקטים</h1>'
         '<p>לקבוע את סדר הבנייה וההריסה כשבמחלקה יש גם אב וגם שדות שהם אובייקטים.</p>', layout="title")

idea = Scene("idea", "הרעיון", [
    P("שדה יכול להיות אובייקט של מחלקה אחרת, עם בנאי והורס משלו.", do=show("y")),
    P("גוף הבנאי רשאי להשתמש בשדות, ולכן הם חייבים להיות בנויים לפני שהגוף מתחיל לרוץ."),
    P("מה שמתקבל הוא שלושה שלבים. קודם האב,", do=show("y-r0", "y-n0")),
    P("אחר כך השדות, לפי הסדר שבו הם מוצהרים במחלקה,", do=show("y-r1", "y-n1", "y-r2", "y-n2")),
    P("ורק בסוף גוף הבנאי.", do=show("y-r3", "y-n3", "i-r1")),
    P("ההריסה, כמו תמיד, הפוכה: קודם גוף ההורס, אחר כך השדות מהאחרון לראשון, ולבסוף האב.",
      do=show("y-x3", "y-x2", "y-x1", "y-x0", "i-r2"), hold=0.4),
], stage=f'<div class="cx-stack">{lay}</div>',
   panel=st.card("i-r1", "rule", "🔑 <b>בנייה:</b> אב, שדות לפי ההצהרה, גוף")
         + st.card("i-r2", "rule", "🔑 <b>הריסה:</b> גוף, שדות מהסוף, אב"))

ex1 = Scene("ex1", "אב, שדות, גוף", [
    P("הנה תכנית. <code>D</code> יורשת מ-<code>K</code>, ויש לה שני שדות: <code>s</code> ואחריו <code>r</code>.",
      say=f"הנה תכנית. {D} יורשת מ{K}, ויש לה שני שדות: {S}, ואחריו {R}.", do=show("a", "ao", "a-hl4")),
    P("כל בנאי מדפיס את שם המחלקה שלו. נבנה אובייקט אחד, <code>d</code>.",
      say=f"כל בנאי מדפיס את שם המחלקה שלו. נבנה אובייקט אחד, {D}.", do=hide("a-hl4") + show("a-hl11", "a-t11")),
    P("שלב ראשון, האב: <code>K</code>.", say=f"שלב ראשון, האב: {K}.", do=show("a-hl4", "ao-o0")),
    P("שלב שני, השדות. <code>s</code> מוצהר ראשון, ולכן <code>S</code> ואחריו <code>R</code>.",
      say=f"שלב שני, השדות. {S} מוצהר ראשון, ולכן {S}, ואחריו {R}.",
      do=hide("a-hl4") + show("a-hl5", "a-hl6", "a-t5", "a-t6", "ao-o1", "ao-o2")),
    P("שלב שלישי, גוף הבנאי: <code>D</code>.", say=f"שלב שלישי, גוף הבנאי: {D}.",
      do=hide("a-hl5", "a-hl6") + show("a-hl7", "ao-o3")),
    P("בסוף הפונקציה הראשית <code>d</code> נהרס. קודם גוף ההורס: <code>~D</code>.",
      say=f"בסוף הפונקציה הראשית {D} נהרס. קודם גוף ההורס: {TL} {D}.",
      do=hide("a-hl7", "a-hl11") + show("a-hl12", "a-t12", "ao-o4")),
    P("אחר כך השדות, מהאחרון לראשון: <code>~R</code>, ואז <code>~S</code>.",
      say=f"אחר כך השדות, מהאחרון לראשון: {TL} {R}, ואז {TL} {S}.", do=show("ao-o5", "ao-o6")),
    P("ובסוף האב: <code>~K</code>.", say=f"ובסוף האב: {TL} {K}.", do=show("ao-o7", "a1-c")),
    P("שימו לב שגוף ההורס רץ ראשון, כשהשדות עוד קיימים, כדי שיוכל להשתמש בהם.", hold=0.4),
], stage=f'<div class="cx-stack">{code1}{out1}</div>',
   panel=st.card("a1-c", "rule", "🔑 <code>K S R D</code>, ובהריסה ההפך המדויק"))

ex2 = Scene("ex2", "שדה שצריך ארגומנט", [
    P("ומה אם לשדה אין בנאי ריק? כאן ל-<code>L</code> יש רק בנאי שמקבל מספר.",
      say=f"ומה אם לשדה אין בנאי ריק? כאן ל{L['l']} יש רק בנאי שמקבל מספר.", do=show("b", "bo", "b-hl3")),
    P("השדה נבנה לפני הגוף, ולכן אי אפשר לתת לו ערך בתוך הגוף. כבר מאוחר מדי.", do=hide("b-hl3") + show("b-hl7")),
    P("את הארגומנט נותנים ברשימת האתחול: <code>a(7)</code>.",
      say=f"את הארגומנט נותנים ברשימת האתחול: {L['a']}, ובסוגריים שבע.", do=hide("b-hl7") + show("b-hl8", "b-t8")),
    P("<code>Box x;</code> השדה נבנה עם שבע, <code>L7</code>, ורק אחריו הגוף, <code>Box</code>.",
      say=f"השורה בּוֹקְס {L['x']}: השדה נבנה עם שבע, {L['l']} שבע, ורק אחריו הגוף, בּוֹקְס.",
      do=show("b-hl12", "bo-o0", "bo-o1")),
    P("אחרי הקו האנכי, ההריסה: גוף ההורס, ואחריו השדה.", do=hide("b-hl8", "b-hl12") + show("bo-o2", "bo-o3", "bo-o4")),
    P("ואם נמחק את <code>a(7)</code> מרשימת האתחול, התכנית לא תתקמפל: אין בנאי של <code>L</code> בלי ארגומנט.",
      say=f"ואם נמחק את {L['a']} של שבע מרשימת האתחול, התכנית לא תתקמפל: אין בנאי של {L['l']} בלי ארגומנט.",
      do=show("b1-c"), hold=0.4),
], stage=f'<div class="cx-stack">{code2}{out2}</div>',
   panel=st.card("b1-c", "trap", "⚠️ שדה בלי בנאי ריק חייב להופיע ברשימת האתחול"))

exam = Scene("exam", "שאלה ממבחן", [
    P("שאלה ממבחן: מה יודפס?", do=show("e")),
    P("<code>B</code> יורשת מ-<code>A</code>, ויש לה שדה <code>c</code> מסוג <code>C</code>.",
      say=f"{L['b']} יורשת מ{L['a']}, ויש לה שדה {L['c']} מהמחלקה {L['c']}.", do=show(f"e-hl{LMEM}")),
    P("וגם: <code>b</code> הוא משתנה גלובלי. גלובלי נבנה לפני שהפונקציה הראשית מתחילה, ונהרס אחרי שהיא מסתיימת.",
      say=f"וגם: {L['b']} הוא משתנה גלובלי. גלובלי נבנה לפני שהפונקציה הראשית מתחילה, ונהרס אחרי שהיא מסתיימת.",
      do=hide(f"e-hl{LMEM}") + show(f"e-hl{LG}", f"e-t{LG}", "e1-c")),
    P("נבנה את <code>b</code>: קודם האב, <code>ea</code>, אחר כך השדה, <code>c</code>, ואז הגוף, <code>eb</code>.",
      say=f"נבנה את {L['b']}: קודם האב, {tok('ea')}, אחר כך השדה, {tok('c')}, ואז הגוף, {tok('eb')}.",
      do=show("eo", "eo-o0", "eo-o1", "eo-o2")),
    P("בפונקציה הראשית: <code>a</code> מדפיס <code>ea</code>, ו-<code>c</code> מדפיס <code>c</code>.",
      say=f"בפונקציה הראשית: {L['a']} מדפיס {tok('ea')}, ו{L['c']} מדפיס {tok('c')}.",
      do=hide(f"e-hl{LG}") + show(f"e-hl{LA}", f"e-hl{LC}", f"e-t{LA}", f"e-t{LC}", "eo-o3", "eo-o4")),
    P("בסוף הפונקציה הראשית נהרסים המקומיים, בסדר הפוך: <code>C</code> ואז <code>A</code>.",
      say=f"בסוף הפונקציה הראשית נהרסים המקומיים, בסדר הפוך: {tok('C')}, ואז {tok('A')}.",
      do=hide(f"e-hl{LA}", f"e-hl{LC}") + show(f"e-hl{LEND}", f"e-t{LEND}", "eo-o5", "eo-o6")),
    P("ורק אז נהרס הגלובלי <code>b</code>: הגוף <code>B</code>, השדה <code>C</code>, והאב <code>A</code>.",
      say=f"ורק אז נהרס הגלובלי {L['b']}: הגוף, {tok('B')}, השדה, {tok('C')}, והאב, {tok('A')}.",
      do=show("eo-o7", "eo-o8", "eo-o9")),
    P("הכול מתחבר למחרוזת אחת, וזו התשובה הנכונה.", do=hide(f"e-hl{LEND}") + show(f"q-ok-{KEY}")),
    P("המלכודת: מי שהורס את <code>b</code> יחד עם המקומיים, או בונה את השדה אחרי הגוף, מגיע לתשובה אחרת.",
      say=f"המלכודת: מי שהורס את {L['b']} יחד עם המקומיים, או בונה את השדה אחרי הגוף, מגיע לתשובה אחרת.",
      do=show(*[f"q-x-{o}" for o, _ in OPTS if o not in (KEY, NOCOMP)])),
    P("והתכנית מתקמפלת: לכל המחלקות יש בנאי ריק.", do=show(f"q-x-{NOCOMP}"), hold=0.5),
], stage=f'<div class="cx-stack">{code_ex}</div>',
   panel=f'<div class="qstem"><span class="qid">{Q["id"]}</span>מה יודפס?</div>'
         + st.options("q", OPTS) + out_ex
         + st.card("e1-c", "ex", "גלובלי: נבנה לפני הפונקציה הראשית, נהרס אחריה"))

recap = Scene("recap", "סיכום", [
    P("לסיכום: אובייקט נבנה בשלושה שלבים. האב, השדות, והגוף.", do=show("r-1")),
    P("השדות נבנים לפי הסדר שבו הם מוצהרים במחלקה.", do=show("r-2")),
    P("ההריסה הפוכה: גוף ההורס, השדות מהאחרון לראשון, ובסוף האב.", do=show("r-3")),
    P("ושדה בלי בנאי ריק מקבל את הארגומנט שלו ברשימת האתחול. נתראה ברמה הבאה.", do=show("r-4"), hold=0.6),
], stage=f'<div class="cx-stack">{co.layers("rl", [("האב", "base"), ("השדות, לפי ההצהרה", "member"), ("גוף הבנאי", "body")], badges=["1", "2", "3"], width=600, size=34, shown=True)}</div>',
   panel=st.card("r-1", "rule", "🔑 אב, שדות, גוף")
         + st.card("r-2", "rule", "🔑 שדות: לפי סדר ההצהרה")
         + st.card("r-3", "rule", "🔑 הריסה: גוף, שדות מהסוף, אב")
         + st.card("r-4", "trap", "⚠️ שדה בלי בנאי ריק: ברשימת האתחול"))

VIDEO = Video("B02", "ctor_order", "שדות שהם אובייקטים", [title, idea, ex1, ex2, exam, recap],
              bank={"22S-B-Q8": KEY})
