# -*- coding: utf-8 -*-
"""B07 · מבחן גמר: סדר בנייה והריסה — boss walkthrough (build: tools/video/vid.py B07).

Source: courses/ctor_order/C07.js (boss lesson: one list in construction order, read backwards for destruction).
Exam anchors (none is a C07 boss bankId or a guided quiz item):
  22B-A-Q11  X/Y with a base X(j), an int ny and a member X Xy, init list ny(i), X(j): `8048408`
  24B-B-Q3   destructor order of G : F, C with two inheritance chains: G, C, A, B, F, E, D
  19A-A-Q16  a global B b(3) with B(int) : A(), virtual destructors, main { A a(3); }
Changed from VIDEO_PLAN on purpose: 22S-B-Q8 moved to B02 (its member topic) and 23B-A-Q14 to B01 (the planned B01
anchor was a twin of the C06-Q1 quiz); 19A-B-Q14 was dropped: its `delete ap` deletes a B through an A* with a
non-virtual destructor, which is undefined behaviour (the C06/C07 lessons say not to rely on such output).
Twin check: none of the three repeats a boss program (18A-A-Q11, 22B-A-Q7, 24B-A-Q6, 24B-B-Q11, 23B-B-Q13, 25B-A-Q5).
The 19A-A-Q16 code says `void main()` (old Visual Studio); it is compiled with `int main()`, which prints the same.
22B-A-Q11 lists two identical options in the bank ('0848480' twice): shown as is.
Every output is compiled and run with clang++ (w_code.run, cached in videos/cpp_cache/).
"""
from vid import P, Scene, Video, show, hide, BANK
import re
import stage as st
import w_code as cx
import w_ctor_order as co
from w_code import LET as L


def code_of(q):
    return re.search(r"```cpp\n(.*?)\n```", q["question"], re.S).group(1)


def key_of(q, out, norm=lambda v: v.strip("`").strip()):
    k = next(o["id"] for o in q["options"] if norm(o["value"]) == out)
    assert k == q["correctId"], (q["id"], k)
    return k


# ---------------------------------------------------------------- Q1: 22B-A-Q11
Q1 = BANK["22B-A-Q11"]
EX1 = code_of(Q1)
OUT1 = cx.run(EX1)
assert OUT1 == "8048408"
K1 = key_of(Q1, OUT1)
SP1 = (EX1.replace("cout << nx; }\n     virtual ~X() { cout << nx; }", "cout << nx << \" \"; }\n     virtual ~X() { cout << nx << \" \"; }")
          .replace("{ cout << ny; }\n     ~Y() { cout << ny; }", "{ cout << ny << \" \"; }\n     ~Y() { cout << ny << \" \"; }")
          .replace("virtual void f() { cout << nx; }", "virtual void f() { cout << nx << \" \"; }"))
TOK1 = cx.run(SP1).split()
assert TOK1 == list(OUT1)
assert cx.run(EX1.replace("y1.X::f();", "")) == "804408"                   # the qualified call prints the 8
NOC1 = next(o["id"] for o in Q1["options"] if "קומפילציה" in o["value"])
E1 = EX1.split("\n")
ln1 = lambda s: next(i + 1 for i, x in enumerate(E1) if x.strip().startswith(s))
LY, LNY, LXY, LOBJ, LCALL1 = ln1("Y(int i=0"), ln1("int ny;"), ln1("X Xy;"), ln1("Y y1(4, 8);"), ln1("y1.X::f();")

# ---------------------------------------------------------------- Q2: 24B-B-Q3 (class bodies are "...": fill them in)
Q2 = BANK["24B-B-Q3"]
EX2 = code_of(Q2)
FULL2 = re.sub(r"class (\w)(.*?)\{\.\.\.\};",
               lambda m: f"struct {m.group(1)}{m.group(2)}{{ ~{m.group(1)}() {{ cout << \"{m.group(1)} \"; }} }};", EX2)
assert "..." not in FULL2 and FULL2.count("struct") == 7
DT2 = cx.run(FULL2).split()
assert DT2 == ["G", "C", "A", "B", "F", "E", "D"]
K2 = key_of(Q2, ", ".join(DT2))
CT2 = cx.run(re.sub(r"~(\w)\(\) \{ cout << \"\w \"; \}", r'\1() { cout << "\1 "; }', FULL2)).split()
assert CT2 == ["D", "E", "F", "B", "A", "C", "G"] and CT2 == DT2[::-1]
UP2 = next(o["id"] for o in Q2["options"] if o["value"].replace(" ", "") == ",".join(CT2))   # the construction order
NONE2 = next(o["id"] for o in Q2["options"] if "אף" in o["value"])
E2 = EX2.split("\n")
LG2 = next(i + 1 for i, x in enumerate(E2) if x.startswith("class G"))
LC2 = next(i + 1 for i, x in enumerate(E2) if x.startswith("class C"))
LF2 = next(i + 1 for i, x in enumerate(E2) if x.startswith("class F"))
LE2 = next(i + 1 for i, x in enumerate(E2) if x.startswith("class E"))

# ---------------------------------------------------------------- Q3: 19A-A-Q16 (void main -> int main to compile)
Q3 = BANK["19A-A-Q16"]
EX3 = code_of(Q3)
RUN3 = EX3.replace("void main()", "int main()")
assert RUN3 != EX3
OUT3 = re.sub(r"\s+", " ", cx.run(RUN3)).strip()
assert OUT3 == "A empty B int A int destroy A destroy B destroy A"
K3 = key_of(Q3, OUT3)
TOK3 = ["A empty", "B int", "A int", "destroy A", "destroy B", "destroy A"]
assert " ".join(TOK3) == OUT3
E3 = EX3.split("\n")
ln3 = lambda s: next(i + 1 for i, x in enumerate(E3) if x.strip().startswith(s))
LBI, LGB, LMAIN3 = ln3("B(int):A()"), ln3("B b(3);"), ln3("void main()")

# ---------------------------------------------------------------- stage pieces
c1 = cx.code("e1", EX1, tags={LY: ("סדר: X, ny, Xy", "none"), LOBJ: "ctor", LCALL1: ("X::f", "none")}, size=21)
o1 = cx.outstrip("p1", TOK1)
c2 = cx.code("e2", EX2, tags={LG2: ("F ואז C", "none")}, size=30)
o2b = cx.outstrip("p2b", CT2, label="בנייה")
o2d = cx.outstrip("p2d", DT2, label="הריסה")
c3 = cx.code("e3", EX3, tags={LBI: ("A() מפורש", "ctor"), LGB: ("גלובלי", "ctor"), LMAIN3: ("int main", "none")}, size=23)
o3 = cx.outstrip("p3", TOK3)
OPT1 = [(o["id"], co.md(o["value"])) for o in Q1["options"]]
OPT2 = [(o["id"], co.md(o["value"])) for o in Q2["options"]]
OPT3 = [(o["id"], co.md(o["value"])) for o in Q3["options"]]

LE = lambda c: L[c.lower()]
NY, XY = f"אֶן {L['y']}", f"{L['x']} {L['y']} גדולה"
SP = {"8": "שמונה", "0": "אפס", "4": "ארבע"}
NUMS1 = "שמונה, אפס, ארבע, שמונה, ארבע, אפס, שמונה"


def stem(q, text):
    return f'<div class="qstem"><span class="qid">{q["id"]}</span>{text}</div>'


# ---------------------------------------------------------------- scenes
title = Scene("title", "", [
    P("זה מבחן הגמר של סדר בנייה והריסה. נפתור שלוש שאלות אמיתיות ממבחנים."),
    P("השיטה זהה בכל אחת: רושמים את כל מה שנבנה לפי הזמן, ואז קוראים את הרשימה מהסוף כדי לקבל את ההריסה."),
    P("ובכל אובייקט בודקים שלוש רמות: אבות, שדות, גוף.", hold=0.4),
], stage='<div class="kicker">B07 · סדר בנייה והריסה</div><h1>מבחן גמר: סדר בנייה והריסה</h1>'
         '<p>לפתור שאלות אמיתיות מהמבחנים על סדר בנייה והריסה.</p>', layout="title")

exam1 = Scene("exam1", "שאלה ראשונה", [
    P("שאלה ראשונה: מה מדפיסה התכנית?", do=show("e1")),
    P("<code>Y</code> יורשת מ-<code>X</code>, ויש לה שני שדות: <code>ny</code>, מספר, ואחריו <code>Xy</code>, אובייקט מסוג <code>X</code>.",
      say=f"{L['y']} יורשת מ{L['x']}, ויש לה שני שדות: {NY}, מספר, ואחריו {XY}, אובייקט מהמחלקה {L['x']}.",
      do=show(f"e1-hl{LNY}", f"e1-hl{LXY}")),
    P("ברשימת האתחול <code>ny</code> כתוב לפני <code>X</code>. אבל אנחנו כבר יודעים: הסדר לא נקבע שם.",
      say=f"ברשימת האתחול {NY} כתוב לפני {L['x']}. אבל אנחנו כבר יודעים: הסדר לא נקבע שם.",
      do=hide(f"e1-hl{LNY}", f"e1-hl{LXY}") + show(f"e1-hl{LY}", f"e1-t{LY}")),
    P("<code>Y y1(4, 8);</code> קודם האב, עם <code>j</code> שהוא שמונה. הבנאי שלו מדפיס שמונה.",
      say=f"השורה {L['y']} {L['y']} אחת, של ארבע ושמונה: קודם האב, עם {L['j']} שהוא שמונה. הבנאי שלו מדפיס שמונה.",
      do=hide(f"e1-hl{LY}") + show(f"e1-hl{LOBJ}", f"e1-t{LOBJ}", "p1", "p1-o0")),
    P("אחר כך השדות לפי ההצהרה. <code>ny</code> מקבל ארבע בשקט, ו-<code>Xy</code> נבנה בבנאי ברירת המחדל: אפס.",
      say=f"אחר כך השדות לפי ההצהרה. {NY} מקבל ארבע בשקט, ו{XY} נבנה בבנאי ברירת המחדל: אפס.", do=show("p1-o1")),
    P("ואז גוף הבנאי מדפיס את <code>ny</code>: ארבע.", say=f"ואז גוף הבנאי מדפיס את {NY}: ארבע.", do=show("p1-o2")),
    P("<code>y1.X::f()</code> קורא בשם מלא לגרסה של <code>X</code>, שמדפיסה את <code>nx</code>: שמונה.",
      say=f"הקריאה {L['x']} נקודתיים נקודתיים {L['f']} קוראת בשם מלא לגרסה של {L['x']}, שמדפיסה את אֶן {L['x']}: שמונה.",
      do=hide(f"e1-hl{LOBJ}") + show(f"e1-hl{LCALL1}", f"e1-t{LCALL1}", "p1-o3")),
    P("בסוף, ההריסה הפוכה: גוף ההורס מדפיס ארבע, השדה <code>Xy</code> מדפיס אפס, והאב מדפיס שמונה.",
      say=f"בסוף, ההריסה הפוכה: גוף ההורס מדפיס ארבע, השדה {XY} מדפיס אפס, והאב מדפיס שמונה.",
      do=hide(f"e1-hl{LCALL1}") + show("p1-o4", "p1-o5", "p1-o6")),
    P(f"הפלט: {NUMS1}. זו התשובה הנכונה.", do=show(f"q1-ok-{K1}")),
    P("התשובות שמתחילות באפס בונות את השדה לפני האב, כמו ברשימת האתחול. והתכנית מתקמפלת.",
      do=show(*[f"q1-x-{o}" for o, _ in OPT1 if o != K1]), hold=0.5),
], stage=f'<div class="cx-stack">{c1}</div>',
   panel=stem(Q1, "מה מדפיסה התכנית הבאה?") + st.options("q1", OPT1) + o1)

exam2 = Scene("exam2", "שאלה שנייה", [
    P("שאלה שנייה: באיזה סדר ייקראו ההורסים? כאן בכלל אין גוף למחלקות, רק עץ ירושה.", do=show("e2")),
    P("נתחיל מהבנייה, ואז נהפוך. <code>G</code> יורשת מ-<code>F</code> ואחריו מ-<code>C</code>, לפי רשימת הירושה.",
      say=f"נתחיל מהבנייה, ואז נהפוך. {L['g']} יורשת מ{L['f']} ואחריו מ{L['c']}, לפי רשימת הירושה.",
      do=show(f"e2-hl{LG2}", f"e2-t{LG2}")),
    P("כדי לבנות את <code>F</code> צריך קודם את כל השרשרת שלו: <code>D</code>, <code>E</code>, ואז <code>F</code>.",
      say=f"כדי לבנות את {L['f']} צריך קודם את כל השרשרת שלו: {L['d']}, {L['e']}, ואז {L['f']}.",
      do=show(f"e2-hl{LF2}", f"e2-hl{LE2}", "p2b", "p2b-o0", "p2b-o1", "p2b-o2")),
    P("אחר כך <code>C</code>, שיורשת מ-<code>B</code> ואחריו מ-<code>A</code>: <code>B</code>, <code>A</code>, ואז <code>C</code>.",
      say=f"אחר כך {L['c']}, שיורשת מ{L['b']} ואחריו מ{L['a']}: {L['b']}, {L['a']}, ואז {L['c']}.",
      do=hide(f"e2-hl{LF2}", f"e2-hl{LE2}") + show(f"e2-hl{LC2}", "p2b-o3", "p2b-o4", "p2b-o5")),
    P("ובסוף <code>G</code> עצמה.", say=f"ובסוף {L['g']} עצמה.", do=show("p2b-o6")),
    P("ההריסה היא הרשימה הזאת מהסוף: <code>G</code>, <code>C</code>, <code>A</code>, <code>B</code>, <code>F</code>, <code>E</code>, <code>D</code>.",
      say=f"ההריסה היא הרשימה הזאת מהסוף: {', '.join(LE(c) for c in DT2)}.",
      do=hide(f"e2-hl{LC2}", f"e2-hl{LG2}") + show("p2d", *[f"p2d-o{k}" for k in range(7)])),
    P("זו התשובה הנכונה.", do=show(f"q2-ok-{K2}")),
    P("המלכודת: התשובה שמתחילה ב-<code>D</code> היא בדיוק סדר הבנייה, לא ההריסה.",
      say=f"המלכודת: התשובה שמתחילה ב{L['d']} היא בדיוק סדר הבנייה, לא ההריסה.", do=show(f"q2-x-{UP2}")),
    P("והתשובה הנוספת מערבבת את שתי השרשראות. כל שרשרת נבנית במלואה לפני הבאה.",
      do=show(*[f"q2-x-{o}" for o, _ in OPT2 if o not in (K2, UP2)]), hold=0.5),
], stage=f'<div class="cx-stack">{c2}{o2b}{o2d}</div>',
   panel=stem(Q2, "באיזה סדר ייקראו ההורסים? (משמאל לימין)") + st.options("q2", OPT2))

exam3 = Scene("exam3", "שאלה שלישית", [
    P("שאלה שלישית: מה יודפס? שימו לב, בקוד המקורי כתוב <code>void main</code>. זה לא משנה את הפלט.",
      say="שאלה שלישית: מה יודפס? שימו לב, בקוד המקורי כתוב ווֹיד מֵיין. זה לא משנה את הפלט.",
      do=show("e3", f"e3-t{LMAIN3}")),
    P("קודם הגלובלי <code>b</code>, עם שלוש. הבנאי <code>B(int)</code> כותב ברשימת האתחול <code>A()</code>.",
      say=f"קודם הגלובלי {L['b']}, עם שלוש. הבנאי של {L['b']} שמקבל מספר כותב ברשימת האתחול את הבנאי הריק של {L['a']}.",
      do=show(f"e3-hl{LGB}", f"e3-t{LGB}", f"e3-hl{LBI}", f"e3-t{LBI}")),
    P("לכן האב נבנה בבנאי הריק: <code>A empty</code>, ואחריו גוף הבנאי: <code>B int</code>.",
      say=f"לכן האב נבנה בבנאי הריק, ומודפס {L['a']} אֶמְפְּטִי. אחריו גוף הבנאי: {L['b']} אִינְט.",
      do=show("p3", "p3-o0", "p3-o1")),
    P("בפונקציה הראשית נבנה <code>a(3)</code>, בבנאי שמקבל מספר: <code>A int</code>.",
      say=f"בפונקציה הראשית נבנה {L['a']} של שלוש, בבנאי שמקבל מספר: {L['a']} אִינְט.",
      do=hide(f"e3-hl{LGB}", f"e3-hl{LBI}") + show(f"e3-hl{LMAIN3}", "p3-o2")),
    P("הפונקציה הראשית מסתיימת, והמקומי נהרס: <code>destroy A</code>.",
      say=f"הפונקציה הראשית מסתיימת, והמקומי נהרס: דִּיסְטְרוֹי {L['a']}.", do=show("p3-o3")),
    P("ורק אחריה נהרס הגלובלי, מהנגזרת אל האב: <code>destroy B</code>, ואז <code>destroy A</code>.",
      say=f"ורק אחריה נהרס הגלובלי, מהנגזרת אל האב: דִּיסְטְרוֹי {L['b']}, ואז דִּיסְטְרוֹי {L['a']}.",
      do=hide(f"e3-hl{LMAIN3}") + show("p3-o4", "p3-o5")),
    P("זו התשובה הנכונה.", do=show(f"q3-ok-{K3}")),
    P("שאר התשובות שוכחות שהגלובלי נבנה ראשון, או בונות את האב עם שלוש. אבל הבנאי בחר במפורש בבנאי הריק.",
      do=show(*[f"q3-x-{o}" for o, _ in OPT3 if o != K3]), hold=0.5),
], stage=f'<div class="cx-stack">{c3}</div>',
   panel=stem(Q3, "מה יודפס עבור הקוד?") + st.options("q3", OPT3) + o3)

recap = Scene("recap", "סיכום", [
    P("לסיכום השיטה: רושמים את כל מה שנבנה, לפי הזמן. גלובליים לפני הפונקציה הראשית.", do=show("r-1")),
    P("בכל אובייקט: אבות לפי רשימת הירושה, שדות לפי ההצהרה, ובסוף הגוף. רשימת האתחול רק בוחרת בנאים.", do=show("r-2")),
    P("ואת ההריסה קוראים מהסוף: מקומיים בסוף הבלוק, וגלובליים וסטטיים אחרי הפונקציה הראשית.", do=show("r-3")),
    P("בהצלחה במבחן!", hold=0.8),
], stage=f'<div class="cx-stack">{co.layers("rl", [("אבות, לפי רשימת הירושה", "base"), ("שדות, לפי ההצהרה", "member"), ("גוף הבנאי", "body")], badges=["1", "2", "3"], width=640, size=34, shown=True)}</div>',
   panel=st.card("r-1", "rule", "🔑 רשימה אחת לפי זמן הבנייה")
         + st.card("r-2", "rule", "🔑 אבות, שדות, גוף")
         + st.card("r-3", "rule", "🔑 ההריסה: הרשימה מהסוף"))

VIDEO = Video("B07", "ctor_order", "מבחן גמר: סדר בנייה והריסה", [title, exam1, exam2, exam3, recap],
              bank={"22B-A-Q11": K1, "24B-B-Q3": K2, "19A-A-Q16": K3})
