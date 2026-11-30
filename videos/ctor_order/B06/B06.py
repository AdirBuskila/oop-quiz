# -*- coding: utf-8 -*-
"""B06 · הורס וירטואלי וקריאות בתוך בנאי — video script (build: tools/video/vid.py B06).

Source: courses/ctor_order/C06.js (lesson + goal). Exam anchor: 22B-A-Q3 (method() called from baseMethod, from ~A
and from a virtual ~Base: `from A / from A / from Base`), which no guided quiz uses.
Avoided: the C06 quiz programs (B/D with a virtual ~B and new D, the same with a member M, an array of B* with new D
and new B, "which change makes ~D run", B() { f(); } with D d; d.f();, whoAmI in every ctor/dtor through new D),
the other C0x quiz programs and the C07 boss items. Worked examples use new classes: a three-level chain
Shape <- Poly <- Tri deleted through a Poly* (the virtual ~Shape makes every destructor below it virtual), and
Item/Gem where the base constructor stores cost() in a field (the stored value is the base version).
delete through a base pointer without a virtual destructor is undefined behaviour: it is stated, never run.
Every output is compiled and run with clang++ (w_code.run, cached in videos/cpp_cache/).
"""
from vid import P, Scene, Video, show, hide, BANK
import re, html
import stage as st
import w_code as cx
import w_ctor_order as co
from w_code import LET as L

# ---------------------------------------------------------------- example 1: virtual destructor down a chain
SRC1 = """struct Shape {
    virtual ~Shape() { cout << "~Shape "; }
};
struct Poly : Shape {
    ~Poly() { cout << "~Poly "; }
};
struct Tri : Poly {
    ~Tri() { cout << "~Tri "; }
};
int main() {
    Poly* p = new Tri;
    delete p;
}"""
OUT1 = cx.run(SRC1).split()
assert OUT1 == ["~Tri", "~Poly", "~Shape"]
# Poly never wrote "virtual": its destructor is virtual because Shape's is (deleting through Shape* works the same)
assert cx.run(SRC1.replace("Poly* p = new Tri;", "Shape* p = new Tri;")).split() == OUT1

# ---------------------------------------------------------------- example 2: a virtual call inside the base constructor
SRC2 = """struct Item {
    int price;
    Item() { price = cost(); }
    virtual int cost() { return 1; }
    virtual ~Item() {}
};
struct Gem : Item {
    int cost() { return 100; }
};
int main() {
    Gem g;
    cout << g.price << " " << g.cost();
}"""
OUT2 = cx.run(SRC2).split()
assert OUT2 == ["1", "100"]

# ---------------------------------------------------------------- exam 22B-A-Q3
Q = BANK["22B-A-Q3"]
EX = re.search(r"```cpp\n(.*?)\n```", Q["question"], re.S).group(1)
EXOUT = cx.run(EX)
assert EXOUT == "from A from A from Base"


def opt_html(v):
    m = re.fullmatch(r"```\n(.*?)\n```", v.strip(), re.S)
    return "<code>" + "<br>".join(html.escape(x) for x in m.group(1).split("\n")) + "</code>" if m else co.md(v)


def opt_lines(v):
    return re.fullmatch(r"```\n(.*?)\n```", v.strip(), re.S).group(1).split("\n")


OPTS = [(o["id"], opt_html(o["value"])) for o in Q["options"]]
KEY = next(o["id"] for o in Q["options"] if " ".join(opt_lines(o["value"])) == EXOUT)
assert KEY == Q["correctId"] == "a"
EXL = EX.split("\n")
ln = lambda s: EXL.index(s) + 1
LBM, LDB, LBASEM, LAM, LDA = (ln("     virtual ~Base() { method(); }"), ln("     void baseMethod() { method(); }"),
                              ln('     virtual void method() { std::cout << "from Base" << std::endl; }'),
                              ln('     void method() { std::cout << "from A" << std::endl; }'),
                              ln("     ~A() { method(); }"))
LNEW, LCALL, LDEL = ln("     Base* base = new A;"), ln("     base->baseMethod();"), ln("     delete base;")
assert LBM < LDB                                     # LBM = line of ~Base, LDB = line of baseMethod
OUTL = ["from A", "from A", "from Base"]

# ---------------------------------------------------------------- stage pieces
code1 = cx.code("a", SRC1, tags={2: ("virtual", "ok"), 11: ("Poly* אל Tri", "none"), 12: "dtor"}, size=28)
out1 = cx.outstrip("ao", OUT1)
code2 = cx.code("b", SRC2, tags={3: ("Item::cost", "ctor")}, size=27)
out2 = cx.outstrip("bo", OUT2)
code_ex = cx.code("e", EX, tags={LCALL: ("A", "ok"), LDEL: "dtor"}, size=22)
out_ex = cx.outstrip("eo", OUTL)

SH, PO, TR = "שֵׁייפּ", "פּוֹלִי", "טְרַאי"
IT, GE, CO = "אַייטֶם", "ג'ֶם", "קוֹסְט"
BA, ME, BM = "בֵּייס", "מֶתוֹד", "בֵּייס מֶתוֹד"
TL = "טילדה"

# ---------------------------------------------------------------- scenes
title = Scene("title", "", [
    P("בסרטון הזה נחבר בין סדר הבנייה וההריסה לבין פונקציות וירטואליות."),
    P("נראה מתי מחיקה דרך מצביע לאב הורסת את כל האובייקט, ואיזו גרסה של פונקציה וירטואלית רצה בתוך בנאי והורס."),
    P("ובסוף נפתור שאלה אמיתית ממבחן.", hold=0.4),
], stage='<div class="kicker">B06 · סדר בנייה והריסה</div><h1>הורס וירטואלי וקריאות בתוך בנאי</h1>'
         '<p>לדעת מתי delete דרך מצביע לאב הורס את כל האובייקט, ואיזו גרסה של פונקציה וירטואלית נקראת בתוך בנאי והורס.</p>',
   layout="title")

idea = Scene("idea", "הרעיון", [
    P("מצביע לאב יכול להצביע על אובייקט של נגזרת. הבנייה תמיד מלאה, מהאב אל הנגזרת.", do=show("i-1")),
    P("השאלה היא מה קורה במחיקה דרך המצביע הזה.",),
    P("אם ההורס של האב וירטואלי, נבחר ההורס של הסוג האמיתי, וכל האובייקט נהרס כרגיל.", do=show("i-2")),
    P("אם הוא לא וירטואלי, זו התנהגות לא מוגדרת. אין פלט שאפשר לסמוך עליו, ולכן לאב תמיד נותנים הורס וירטואלי.",
      do=show("i-3")),
    P("ועוד כלל: בזמן שהבנאי של האב רץ, החלק של הנגזרת עוד לא קיים.", do=show("i-4")),
    P("לכן קריאה וירטואלית בתוך הבנאי של האב מגיעה לגרסה של האב. ובהורס של האב זה אותו דבר, כי החלק של הנגזרת כבר נהרס.",
      do=show("i-5"), hold=0.4),
], stage=st.card("i-1", "ex", "<code>Base* p = new Derived;</code> בנייה מלאה")
         + st.card("i-2", "rule", "🔑 הורס <code>virtual</code> באב: <code>delete p</code> הורס הכול")
         + st.card("i-3", "trap", "⚠️ בלי <code>virtual</code>: התנהגות לא מוגדרת"),
   panel=st.card("i-4", "rule", "🔑 בתוך הבנאי של האב, האובייקט עוד <b>אב</b>")
         + st.card("i-5", "rule", "🔑 וגם בתוך ההורס של האב"))

ex1 = Scene("ex1", "הורס וירטואלי בשרשרת", [
    P("שלוש מחלקות בשרשרת, וההורס של <code>Shape</code>, השורש, וירטואלי.",
      say=f"שלוש מחלקות בשרשרת, וההורס של {SH}, השורש, וירטואלי.", do=show("a", "ao", "a-hl2", "a-t2")),
    P("ב-<code>Poly</code> וב-<code>Tri</code> לא כתוב <code>virtual</code>, אבל זה לא משנה.",
      say=f"ב{PO} וב{TR} לא כתוב וירטואלי, אבל זה לא משנה.", do=hide("a-hl2") + show("a-hl5", "a-hl8")),
    P("הורס של מחלקה שהאב שלה עם הורס וירטואלי הוא וירטואלי בעצמו, לאורך כל השרשרת.", do=show("a1-c")),
    P("עכשיו מצביע מסוג <code>Poly</code> מצביע על אובייקט <code>Tri</code>.",
      say=f"עכשיו מצביע מסוג {PO} מצביע על אובייקט {TR}.", do=hide("a-hl5", "a-hl8") + show("a-hl11", "a-t11")),
    P("במחיקה נבחר ההורס של הסוג האמיתי, <code>Tri</code>, וממנו ממשיכים כרגיל אל האבות.",
      say=f"במחיקה נבחר ההורס של הסוג האמיתי, {TR}, וממנו ממשיכים כרגיל אל האבות.",
      do=hide("a-hl11") + show("a-hl12", "a-t12", "ao-o0", "ao-o1", "ao-o2")),
    P("כל שלושת החלקים נהרסו, מהנגזרת אל השורש.", do=show("a2-c")),
    P("ואילו ההורס של השורש לא היה וירטואלי, אי אפשר היה לדעת מה יקרה. לכן לא נריץ את זה.", hold=0.4),
], stage=f'<div class="cx-stack">{code1}{out1}</div>',
   panel=st.card("a1-c", "rule", "🔑 <code>virtual</code> בהורס השורש עובר לכל הנגזרות")
         + st.card("a2-c", "ex", "נבחר ההורס של הסוג האמיתי, והשרשרת ממשיכה"))

ex2 = Scene("ex2", "וירטואלי בתוך בנאי", [
    P("עכשיו קריאה וירטואלית בתוך בנאי. הבנאי של <code>Item</code> שומר בשדה <code>price</code> את מה ש-<code>cost</code> מחזירה.",
      say=f"עכשיו קריאה וירטואלית בתוך בנאי. הבנאי של {IT} שומר בשדה פְּרַייס את מה ש{CO} מחזירה.",
      do=show("b", "bo", "b-hl3")),
    P("<code>Gem</code> דורסת את <code>cost</code> ומחזירה מאה.",
      say=f"{GE} דורסת את {CO} ומחזירה מאה.", do=hide("b-hl3") + show("b-hl8")),
    P("נבנה <code>Gem g;</code>. קודם רץ הבנאי של האב, <code>Item</code>.",
      say=f"נבנה {GE} {L['g']}. קודם רץ הבנאי של האב, {IT}.", do=hide("b-hl8") + show("b-hl11", "b-hl3", "b-t3")),
    P("ברגע הזה החלק של <code>Gem</code> עוד לא נבנה, ולכן הקריאה מגיעה לגרסה של <code>Item</code>. נשמר אחת.",
      say=f"ברגע הזה החלק של {GE} עוד לא נבנה, ולכן הקריאה מגיעה לגרסה של {IT}. נשמר אחת.", do=show("b1-c")),
    P("אחרי שהבנייה הסתיימה, הקריאה ל-<code>cost</code> מגיעה לגרסה של <code>Gem</code>: מאה.",
      say=f"אחרי שהבנייה הסתיימה, הקריאה ל{CO} מגיעה לגרסה של {GE}: מאה.",
      do=hide("b-hl3", "b-hl11") + show("b-hl12", "bo-o0", "bo-o1")),
    P("לכן מודפס אחת ואז מאה. השדה קיבל את הערך של האב, למרות שהאובייקט הוא <code>Gem</code>.",
      say=f"לכן מודפס אחת ואז מאה. השדה קיבל את הערך של האב, למרות שהאובייקט הוא {GE}.",
      do=hide("b-hl12") + show("b2-c"), hold=0.4),
], stage=f'<div class="cx-stack">{code2}{out2}</div>',
   panel=st.card("b1-c", "rule", "🔑 בבנאי של האב: הגרסה של האב")
         + st.card("b2-c", "trap", "⚠️ <code>price</code> נשאר 1, גם אחרי שהבנייה הסתיימה"))

exam = Scene("exam", "שאלה ממבחן", [
    P("שאלה ממבחן: מה מדפיסה התכנית?", do=show("e")),
    P("<code>method</code> וירטואלית. היא נקראת משלושה מקומות: מ-<code>baseMethod</code>, מההורס של <code>A</code>, ומההורס של <code>Base</code>.",
      say=f"{ME} וירטואלית. היא נקראת משלושה מקומות: מ{BM}, מההורס של {L['a']}, ומההורס של {BA}.",
      do=show(f"e-hl{LDB}", f"e-hl{LDA}", f"e-hl{LBM}")),
    P("והמצביע <code>base</code> מצביע על אובייקט <code>A</code>.",
      say=f"והמצביע {BA} מצביע על אובייקט {L['a']}.", do=hide(f"e-hl{LDB}", f"e-hl{LDA}", f"e-hl{LBM}") + show(f"e-hl{LNEW}")),
    P("הקריאה הראשונה: <code>baseMethod</code> רצה על אובייקט שכבר בנוי. לכן מגיעים לגרסה של <code>A</code>.",
      say=f"הקריאה הראשונה: {BM} רצה על אובייקט שכבר בנוי. לכן מגיעים לגרסה של {L['a']}.",
      do=hide(f"e-hl{LNEW}") + show(f"e-hl{LCALL}", f"e-t{LCALL}", "eo", "eo-o0")),
    P("עכשיו המחיקה. ההורס של <code>Base</code> וירטואלי, ולכן קודם רץ ההורס של <code>A</code>.",
      say=f"עכשיו המחיקה. ההורס של {BA} וירטואלי, ולכן קודם רץ ההורס של {L['a']}.",
      do=hide(f"e-hl{LCALL}") + show(f"e-hl{LDEL}", f"e-t{LDEL}", f"e-hl{LDA}")),
    P("בתוכו האובייקט עדיין <code>A</code>, ולכן שוב הגרסה של <code>A</code>.",
      say=f"בתוכו האובייקט עדיין {L['a']}, ולכן שוב הגרסה של {L['a']}.", do=show("eo-o1")),
    P("אחריו רץ ההורס של <code>Base</code>. החלק של <code>A</code> כבר נהרס, ולכן הקריאה מגיעה לגרסה של <code>Base</code>.",
      say=f"אחריו רץ ההורס של {BA}. החלק של {L['a']} כבר נהרס, ולכן הקריאה מגיעה לגרסה של {BA}.",
      do=hide(f"e-hl{LDA}") + show(f"e-hl{LBM}", f"e-hl{LBASEM}", "eo-o2")),
    P("פעמיים מהנגזרת, ופעם אחת מהאב. זו התשובה הנכונה.", do=hide(f"e-hl{LBM}", f"e-hl{LBASEM}") + show(f"q-ok-{KEY}")),
    P("המלכודת: לשכוח שבתוך ההורס של האב, האובייקט כבר לא נגזרת.",
      do=show(*[f"q-x-{o}" for o, _ in OPTS if o != KEY]), hold=0.5),
], stage=f'<div class="cx-stack">{code_ex}</div>',
   panel=f'<div class="qstem"><span class="qid">{Q["id"]}</span>מה מדפיסה התכנית הבאה?</div>'
         + st.options("q", OPTS) + out_ex)

recap = Scene("recap", "סיכום", [
    P("לסיכום: מחיקה דרך מצביע לאב הורסת את כל האובייקט רק כשההורס של האב וירטואלי.", do=show("r-1")),
    P("הורס וירטואלי בשורש הופך את כל ההורסים שמתחתיו לוירטואליים.", do=show("r-2")),
    P("בלי הורס וירטואלי, המחיקה היא התנהגות לא מוגדרת.", do=show("r-3")),
    P("ובתוך בנאי או הורס של האב, קריאה וירטואלית מגיעה לגרסה של האב. נתראה ברמה הבאה.", do=show("r-4"), hold=0.6),
], stage=f'<div class="cx-stack">{cx.code("rc", SRC2, size=27)}</div>',
   panel=st.card("r-1", "rule", "🔑 <code>virtual ~Base()</code>: <code>delete</code> הורס הכול")
         + st.card("r-2", "rule", "🔑 וירטואלי בשורש: וירטואלי לכל השרשרת")
         + st.card("r-3", "trap", "⚠️ בלי <code>virtual</code>: התנהגות לא מוגדרת")
         + st.card("r-4", "rule", "🔑 בבנאי ובהורס של האב: הגרסה של האב"))

VIDEO = Video("B06", "ctor_order", "הורס וירטואלי וקריאות בתוך בנאי", [title, idea, ex1, ex2, exam, recap],
              bank={"22B-A-Q3": KEY})
