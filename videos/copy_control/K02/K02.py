# -*- coding: utf-8 -*-
"""K02 · העברה והחזרה לפי ערך — video script (build: tools/video/vid.py K02).

Source: courses/copy_control/C02.js (lesson + goal). Exam: an original "בסגנון מבחן" question (bank={}), a counter
class (answer 2) with a by-value parameter, a pointer parameter and a function that returns a copy of a reference, where the
trap is `stamp(pick(a))`: the parameter is built straight from the returned temporary (C++17), so it adds no copy.
Avoided on purpose: the planned anchor 22B-A-Q6 (six signatures f1..f6, "how many copy for sure") is a content twin
of the level quiz C02-Q5 (the same six forms, same answer), so solving it would answer that quiz item; the boss item
23B-B-Q9 (ret_obj(const T&) + pass_obj(T)); and the five C02 quiz programs (f/g counter, make() twice, id(K k)
returning k, f(const K&) returning r, f1..f6). Worked examples use a new class D that prints N / C and functions
take / look / point / give / fresh, traced through the printed output instead of a counter.
Every output below is compiled and run with clang++ (w_code.run, cached in videos/cpp_cache/ for the cloud runners).
"""
from vid import P, Scene, Video, show, hide
import stage as st
import w_code as cx
from w_code import LET as L

# ---------------------------------------------------------------- programs (verified)
D_CLASS = """struct D {
    D()         { cout << "N "; }
    D(const D&) { cout << "C "; }
};
"""
FUNS1 = """void take(D d)        { cout << "take "; }
void look(const D& d) { cout << "look "; }
void point(D* p)      { cout << "point "; }
D    give(D& d)       { cout << "give "; return d; }
"""
MAIN1 = """int main() {
    D a;
    take(a);
    look(a);
    point(&a);
    give(a);
}"""
SRC1 = D_CLASS + FUNS1 + MAIN1
OUT1 = cx.run(SRC1).split()
assert OUT1 == ["N", "C", "take", "look", "point", "give", "C"]
# take copies before its body runs; give copies after its body, at the return
BODY1 = MAIN1.split("\n")[1:-1]
STEP1 = [cx.run(D_CLASS + FUNS1 + "int main() {\n" + "\n".join(BODY1[:k]) + "\n}").split() for k in range(1, 6)]
assert STEP1 == [OUT1[:1], OUT1[:3], OUT1[:4], OUT1[:5], OUT1[:7]]

# idea: what a call copies, for each kind of parameter / return type
IDEA = """void f(D d);
void g(const D& d);
void h(D* p);
D    k();"""

# ex2: C++17 elision. A temporary goes straight into its final place
FUNS2 = """void take(D d) { cout << "take "; }
D fresh()       { return D(); }
"""
MAIN2 = """int main() {
    D b = fresh();
    take(D());
    take(b);
}"""
SRC2 = D_CLASS + FUNS2 + MAIN2
OUT2 = cx.run(SRC2).split()
assert OUT2 == ["N", "N", "take", "C", "take"]
BODY2 = MAIN2.split("\n")[1:-1]
assert [cx.run(D_CLASS + FUNS2 + "int main() {\n" + "\n".join(BODY2[:k]) + "\n}").split() for k in (1, 2, 3)] \
    == [OUT2[:1], OUT2[:3], OUT2[:5]]

# exam (original, exam style): how many copies?
EX = """struct Ticket {
    static int n;
    Ticket() {}
    Ticket(const Ticket&) { n++; }
};
int Ticket::n = 0;
Ticket pick(Ticket& t) { return t; }
void stamp(Ticket t) {}
void scan(const Ticket* p) {}
int main() {
    Ticket a;
    stamp(a);
    scan(&a);
    stamp(pick(a));
    cout << Ticket::n;
}"""
assert cx.run(EX) == "2"
EXL = EX.split("\n")


def upto(k):
    """the exam program with main cut after body line k (1-based), printing the counter"""
    body = EXL[10:10 + k]
    return "\n".join(EXL[:10] + body + ["    cout << Ticket::n;", "}"])


assert [cx.run(upto(k)) for k in (1, 2, 3, 4)] == ["0", "1", "1", "2"]
# the trap: stamp(pick(a)) adds 1, not 2. pick copies once; stamp's parameter is built from the temporary directly
TRAP = EX.replace("    stamp(a);\n    scan(&a);\n", "")
assert cx.run(TRAP) == "1"
# and with a named result in between, the parameter does copy: one more
assert cx.run(EX.replace("stamp(pick(a));", "Ticket r = pick(a);\n    stamp(r);")) == "3"
OPTS = [("a", "1"), ("b", "2"), ("c", "3"), ("d", "4")]
ANS = "b"
assert dict(OPTS)[ANS] == cx.run(EX)

# ---------------------------------------------------------------- stage pieces
code_idea = cx.code("i", IDEA, tags={1: ("עותק בכניסה", "copy"), 2: ("בלי עותק", "none"), 3: ("בלי עותק", "none"),
                                     4: ("עותק ביציאה", "copy")}, numbers=False, size=38)
code1 = cx.code("a", SRC1, tags={10: "ctor", 11: ("פרמטר: בנאי העתקה", "copy"), 12: ("הפניה: בלי עותק", "none"),
                                 13: ("מצביע: בלי עותק", "none"), 14: ("החזרה: בנאי העתקה", "copy")}, size=24)
out1 = cx.outstrip("ao", OUT1)
code2 = cx.code("b", SRC2, tags={8: ("נבנה ישירות", "ctor"), 9: ("נבנה ישירות", "ctor"), 10: ("בנאי העתקה", "copy")},
                size=28)
out2 = cx.outstrip("bo", OUT2)
code_ex = cx.code("e", EX, tags={12: ("+1", "copy"), 13: ("+0", "none"), 14: ("+1, לא +2", "copy")}, size=24)

N, C = "אֶן", "סִי"
TAKE, LOOK, POINT, GIVE, FRESH = "טֵייק", "לוּק", "פּוֹינְט", "גִּיב", "פְרֵשׁ"
PICK, STAMP, SCAN, TICKET = "פִּיק", "סְטֶמְפּ", "סְקֶן", "טִיקֶט"


def step(pfx, line, toks, prev=None):
    """highlight line `line` with its tag and show output tokens `toks`; hide the previous highlight"""
    return (hide(f"{pfx}-hl{prev}") if prev else []) + show(f"{pfx}-hl{line}", f"{pfx}-t{line}",
                                                             *[f"{pfx}o-o{k}" for k in toks])


# ---------------------------------------------------------------- scenes
title = Scene("title", "", [
    P("בסרטון הזה נספור כמה פעמים נקרא בנאי העתקה כשקוראים לפונקציות."),
    P("נראה מתי פרמטר או ערך החזרה יוצרים עותק, ומתי לא נוצר עותק בכלל."),
    P("ובסוף נפתור שאלה בסגנון מבחן, עם מלכודת אחת יפה.", hold=0.4),
], stage='<div class="kicker">K02 · בנאי העתקה והשמה</div><h1>העברה והחזרה לפי ערך</h1>'
         '<p>לספור כמה פעמים נקרא בנאי העתקה בקריאות לפונקציות.</p>', layout="title")

idea = Scene("idea", "הרעיון", [
    P("בנאי העתקה לא נקרא רק בשורה עם סימן שוויון. הוא נקרא בכל מקום שבו נוצר עותק חדש של אובייקט.",
      do=show("i")),
    P("בקריאה לפונקציה יש שני מקומות כאלה: הפרמטרים, וערך ההחזרה.", do=show("i-q")),
    P("<code>f(D d)</code> מקבלת את הפרמטר **לפי ערך**: בכל קריאה נבנה אובייקט חדש, כהעתק של הארגומנט.",
      say="אֶף מקבלת את הפרמטר לפי ערך. בכל קריאה נבנה אובייקט חדש, כהעתק של הארגומנט.",
      do=show("i-hl1", "i-t1")),
    P("<code>g(const D&amp; d)</code> מקבלת **הפניה**: הפרמטר הוא שם נוסף לאותו אובייקט, ואין עותק.",
      say="גִ'י מקבלת הפניה. הפרמטר הוא שם נוסף לאותו אובייקט, ואין עותק.",
      do=hide("i-hl1") + show("i-hl2", "i-t2")),
    P("<code>h(D* p)</code> מקבלת **מצביע**: מועברת רק כתובת, ושוב אין עותק של האובייקט.",
      say="אֵייץ' מקבלת מצביע. מועברת רק כתובת, ושוב אין עותק של האובייקט.",
      do=hide("i-hl2") + show("i-hl3", "i-t3")),
    P("ו-<code>k()</code> מחזירה <code>D</code> לפי ערך: ערך ההחזרה הוא אובייקט חדש.",
      say=f"וקֵיי מחזירה {L['d']} לפי ערך. ערך ההחזרה הוא אובייקט חדש.",
      do=hide("i-hl3") + show("i-hl4", "i-t4"), hold=0.3),
    P("הכלל: עותק נוצר רק כשהטיפוס מופיע חשוף, בלי אמפרסנד ובלי כוכבית.", do=hide("i-hl4") + show("i-r1")),
    P("ועוד דבר: מאז סי פלוס פלוס שבע עשרה, ערך זמני נבנה ישירות במקומו הסופי. נראה את זה עוד מעט.",
      do=show("i-r2"), hold=0.4),
], stage=f'<div class="cx-stack">{code_idea}</div>',
   panel=st.card("i-q", "ex", "בכל קריאה בודקים שני מקומות: <b>הפרמטר</b> ו<b>ערך ההחזרה</b>")
         + st.card("i-r1", "rule", "🔑 <b>טיפוס חשוף</b> (בלי <code>&amp;</code>, בלי <code>*</code>) = עותק")
         + st.card("i-r2", "trap", "⚠️ מ-C++17 ערך זמני נבנה ישירות במקומו, בלי העתקה"))

ex1 = Scene("ex1", "ארבע קריאות", [
    P("מחלקה בשם <code>D</code>: הבנאי הרגיל מדפיס <code>N</code>, ובנאי ההעתקה מדפיס <code>C</code>.",
      say=f"מחלקה בשם {L['d']}. הבנאי הרגיל מדפיס {N}, ובנאי ההעתקה מדפיס {C}.", do=show("a", "ao")),
    P("וארבע פונקציות, שכל אחת מדפיסה את השם שלה.", do=show("a1-c")),
    P("<code>D a;</code> בנאי רגיל, <code>N</code>.", say=f"{L['d']} {L['a']}: בנאי רגיל, {N}.", do=step("a", 10, [0])),
    P("<code>take(a)</code> מקבלת לפי ערך. הפרמטר נבנה כהעתק: <code>C</code>.",
      say=f"{TAKE} מקבלת לפי ערך. הפרמטר נבנה כהעתק, {C}.", do=step("a", 11, [1], 10) + show("a-hl5")),
    P("שימו לב לסדר: ה-<code>C</code> מודפס לפני <code>take</code>. העותק נבנה עוד לפני שהגוף מתחיל.",
      say=f"שימו לב לסדר. ה{C} מודפס לפני {TAKE}: העותק נבנה עוד לפני שגוף הפונקציה מתחיל.",
      do=show("ao-o2"), hold=0.3),
    P("<code>look(a)</code> מקבלת הפניה: אין עותק, ורק השם שלה מודפס.",
      say=f"{LOOK} מקבלת הפניה. אין עותק, ורק השם שלה מודפס.",
      do=hide("a-hl5") + step("a", 12, [3], 11) + show("a-hl6")),
    P("<code>point(&amp;a)</code> מקבלת מצביע, כתובת בלבד. גם כאן אין עותק.",
      say=f"{POINT} מקבלת מצביע, כתובת בלבד. גם כאן אין עותק.",
      do=hide("a-hl6") + step("a", 13, [4], 12) + show("a-hl7")),
    P("<code>give(a)</code> מקבלת הפניה, ולכן בכניסה אין עותק, והגוף מדפיס <code>give</code>.",
      say=f"{GIVE} מקבלת הפניה, ולכן בכניסה אין עותק, והגוף מדפיס {GIVE}.",
      do=hide("a-hl7") + hide("a-hl13") + show("a-hl14", "a-hl8", "ao-o5")),
    P("אבל טיפוס ההחזרה הוא <code>D</code> חשוף. <code>return d;</code> בונה אובייקט חדש מתוך ההפניה: <code>C</code>.",
      say=f"אבל טיפוס ההחזרה הוא {L['d']} חשוף. השורה ריטֶרְן {L['d']} בונה אובייקט חדש מתוך ההפניה, {C}.",
      do=show("a-t14", "ao-o6")),
    P("והעותק נוצר גם כשאף אחד לא שומר את התוצאה.", hold=0.3),
    P("סך הכול שתי העתקות: פרמטר לפי ערך אחד, והחזרה לפי ערך אחת.", do=hide("a-hl8", "a-hl14") + show("a2-c"),
      hold=0.4),
], stage=f'<div class="cx-stack">{code1}{out1}</div>',
   panel=st.card("a1-c", "ex", "<code>N</code> בנאי רגיל &nbsp; <code>C</code> בנאי העתקה")
         + st.card("a2-c", "rule", "🔑 <code>D d</code> בפרמטר או <code>D</code> בהחזרה: עותק. <code>&amp;</code> או <code>*</code>: בלי"))

ex2 = Scene("ex2", "ערך זמני", [
    P("עכשיו המלכודת של סי פלוס פלוס שבע עשרה. הפונקציה <code>fresh</code> מחזירה <code>D()</code>, אובייקט זמני.",
      say=f"עכשיו המלכודת של סי פלוס פלוס שבע עשרה. הפונקציה {FRESH} מחזירה אובייקט זמני חדש.",
      do=show("b", "bo", "b-hl6")),
    P("לפי הכלל שלנו היינו מצפים להעתקה בהחזרה, ועוד אחת באתחול של <code>b</code>.",
      say=f"לפי הכלל שלנו היינו מצפים להעתקה בהחזרה, ועוד אחת באתחול של {L['b']}.", do=show("b-hl8")),
    P("אבל ההדפסה היא רק <code>N</code>. האובייקט נבנה פעם אחת, ישירות בתוך <code>b</code>.",
      say=f"אבל ההדפסה היא רק {N}. האובייקט נבנה פעם אחת, ישירות בתוך {L['b']}.",
      do=show("b-t8", "bo-o0")),
    P("זה נקרא ביטול העתקה, ומאז סי פלוס פלוס שבע עשרה הוא מובטח.", do=hide("b-hl6") + show("b1-c"), hold=0.3),
    P("אותו דבר בפרמטר: <code>take(D())</code> בונה את הפרמטר ישירות מהאובייקט הזמני.",
      say=f"אותו דבר בפרמטר. כשמעבירים ל{TAKE} אובייקט זמני, הפרמטר נבנה ישירות ממנו.",
      do=hide("b-hl8") + show("b-hl9")),
    P("לכן מודפס <code>N</code> ואחריו <code>take</code>, בלי <code>C</code> באמצע.",
      say=f"לכן מודפס {N} ואחריו {TAKE}, בלי {C} באמצע.", do=show("b-t9", "bo-o1", "bo-o2"), hold=0.3),
    P("ו-<code>take(b)</code>? הפעם <code>b</code> הוא אובייקט קיים, עם שם, ולכן הפרמטר הוא עותק שלו: <code>C</code>.",
      say=f"ומה עם {TAKE} של {L['b']}? הפעם {L['b']} הוא אובייקט קיים, עם שם, ולכן הפרמטר הוא עותק שלו, {C}.",
      do=hide("b-hl9") + show("b-hl10", "b-t10", "bo-o3", "bo-o4")),
    P("כלומר: מאובייקט זמני בונים ישירות. מאובייקט עם שם, מעתיקים.", do=hide("b-hl10") + show("b2-c"), hold=0.4),
], stage=f'<div class="cx-stack">{code2}{out2}</div>',
   panel=st.card("b1-c", "trap", "⚠️ <code>return D();</code> ו-<code>D b = fresh();</code>: בלי בנאי העתקה")
         + st.card("b2-c", "rule", "🔑 אובייקט זמני: נבנה ישירות. אובייקט עם שם: מועתק"))

exam = Scene("exam", "שאלה בסגנון מבחן", [
    P("ועכשיו שאלה בסגנון מבחן: מה מדפיסה התכנית?", do=show("e")),
    P("המונה <code>n</code> גדל באחת בכל קריאה לבנאי ההעתקה, כלומר הוא סופר עותקים.",
      say=f"המונה {L['n']} גדל באחת בכל קריאה לבנאי ההעתקה, כלומר הוא סופר עותקים.", do=show("e-hl4")),
    P("עוברים על הקריאות. <code>stamp(a)</code> מקבלת לפי ערך: עותק אחד.",
      say=f"עוברים על הקריאות. {STAMP} של {L['a']} מקבלת לפי ערך: עותק אחד.",
      do=hide("e-hl4") + show("e-hl12", "e-t12")),
    P("<code>scan(&amp;a)</code> מקבלת מצביע: אפס.", say=f"{SCAN} מקבלת מצביע: אפס.",
      do=hide("e-hl12") + show("e-hl13", "e-t13")),
    P("והשורה האחרונה היא המלכודת. קודם רצה <code>pick(a)</code>.",
      say=f"והשורה האחרונה היא המלכודת. קודם רצה {PICK} של {L['a']}.", do=hide("e-hl13") + show("e-hl14", "e-hl7")),
    P("היא מקבלת הפניה, אבל מחזירה <code>Ticket</code> לפי ערך, ולכן <code>return t;</code> יוצר עותק אחד.",
      say=f"היא מקבלת הפניה, אבל מחזירה {TICKET} לפי ערך, ולכן ההחזרה יוצרת עותק אחד."),
    P("התוצאה היא אובייקט זמני, והוא עובר ל-<code>stamp</code>, שמקבלת לפי ערך.",
      say=f"התוצאה היא אובייקט זמני, והוא עובר ל{STAMP}, שמקבלת לפי ערך.", do=hide("e-hl7") + show("e-hl8")),
    P("הרבה סופרים כאן עוד עותק. אבל הפרמטר נבנה ישירות מהאובייקט הזמני, כמו שראינו.",
      do=show("e1-c")),
    P("אז השורה הזאת מוסיפה אחת, לא שתיים.", do=hide("e-hl8") + show("e-t14"), hold=0.3),
    P("סך הכול: אחת, ועוד אפס, ועוד אחת. התכנית מדפיסה שתיים.", do=hide("e-hl14") + show("q-ok-b")),
    P("שלוש היא התשובה של מי שמעתיק גם את האובייקט הזמני, ואחת שוכחת את ההחזרה.",
      do=show("q-x-c", "q-x-a")),
    P("וארבע סופרת עותק גם במצביע.", do=show("q-x-d"), hold=0.5),
], stage=f'<div class="cx-stack">{code_ex}</div>',
   panel='<div class="qstem"><span class="qid">בסגנון מבחן</span>מה מדפיסה התכנית?</div>'
         + st.options("q", OPTS)
         + st.card("e1-c", "trap", "⚠️ פרמטר שנבנה מאובייקט זמני: בלי העתקה נוספת"))

recap = Scene("recap", "סיכום", [
    P("לסיכום: בכל קריאה בודקים את הפרמטרים ואת טיפוס ההחזרה.", do=show("r-1", "r-t1", "r-t2", "r-t3", "r-t4")),
    P("טיפוס חשוף יוצר עותק. הפניה או מצביע לא יוצרים.", do=show("r-2")),
    P("עותק של פרמטר נבנה לפני הגוף, ועותק של ערך ההחזרה נבנה ב-<code>return</code>.",
      say="עותק של פרמטר נבנה לפני גוף הפונקציה, ועותק של ערך ההחזרה נבנה בשורת ההחזרה.", do=show("r-3")),
    P("ואובייקט זמני נבנה ישירות במקומו, בלי העתקה. נתראה ברמה הבאה.", do=show("r-4"), hold=0.6),
], stage=f'<div class="cx-stack">{cx.code("r", IDEA, tags={1: ("עותק בכניסה", "copy"), 2: ("בלי עותק", "none"), 3: ("בלי עותק", "none"), 4: ("עותק ביציאה", "copy")}, numbers=False, size=38)}</div>',
   panel=st.card("r-1", "rule", "🔑 בודקים את הפרמטר ואת ערך ההחזרה")
         + st.card("r-2", "rule", "🔑 טיפוס חשוף = עותק; <code>&amp;</code> או <code>*</code> = בלי")
         + st.card("r-3", "ex", "פרמטר: מועתק לפני הגוף. החזרה: מועתקת ב-<code>return</code>")
         + st.card("r-4", "trap", "⚠️ אובייקט זמני נבנה ישירות, בלי בנאי העתקה"))

VIDEO = Video("K02", "copy_control", "העברה והחזרה לפי ערך", [title, idea, ex1, ex2, exam, recap], bank={})
