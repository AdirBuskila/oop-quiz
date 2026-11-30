# -*- coding: utf-8 -*-
"""O05 · בנאי המרה ו-explicit — video script (build: tools/video/vid.py O05).

Source: courses/operators/C05.js (lesson + goal). Exam anchor: 18A-B-Q8 (`X x = 5;` — what makes it compile? a
constructor in X; key a), which no guided quiz uses. Twin check: not a boss item; its sibling 18A-C-Q8 (`X x(5);`) is
not used either, and 18A-A-Q8 (`X x; x = 5;`) is left out on purpose: its key ("a non-constructor member", i.e.
operator=(int)) ignores that a constructor X(int = 0) also makes both lines compile (content doubt, reported).
Avoided on purpose: the five C05 quiz items (f(7) printing ctor7 f7; which line fails with explicit X(int); a free
operator+ with 5 + a and a + 5; which call of f compiles with explicit; B b = 5 through A), and every C07 boss item.
Worked examples use a new struct Meter whose constructor prints: copy-initialization from an int, assignment from an
int (a temporary Meter, then the assignment), and `return int;` from a function returning Meter; then the same three
lines with `explicit` (each one fails alone), and their explicit spellings.
Every output and compile verdict below comes from clang++ (w_code, cached in videos/cpp_cache/).
"""
from vid import P, Scene, Video, show, hide, BANK
import re
import stage as st
import w_code as cx
import w_operators as ox
from w_code import LET as L

# ---------------------------------------------------------------- programs (verified)
SRC1 = """struct Meter {
    int cm;
    Meter(int c) : cm(c) { cout << "M" << c << " "; }
};
Meter half(const Meter& m) { return m.cm / 2; }
int main() {
    Meter a = 150;
    a = 80;
    Meter b = half(a);
    cout << b.cm;
}"""
OUT1 = cx.run(SRC1).split()
assert OUT1 == ["M150", "M80", "M40", "40"]

EXPL = SRC1.replace("    Meter(int c)", "    explicit Meter(int c)")
LINES = {"a = 150": ("Meter a = 150;", "Meter a(150);"), "a = 80": ("a = 80;", "a = Meter(80);"),
         "return": ("return m.cm / 2;", "return Meter(m.cm / 2);")}
FIXED = EXPL
for k, (bad, good) in LINES.items():
    # with explicit, each implicit line fails on its own (the other two already written explicitly)
    others = EXPL
    for k2, (b2, g2) in LINES.items():
        if k2 != k:
            others = others.replace(b2, g2)
    assert not cx.compiles(others), k
    FIXED = FIXED.replace(bad, good)
assert cx.run(FIXED) == cx.run(SRC1)                  # spelled out, explicit changes nothing in the output
assert len(cx.errors(EXPL)) == 3

# exam 18A-B-Q8
Q = BANK["18A-B-Q8"]
assert Q["correctId"] == "a"
OPTS = [(o["id"], re.sub(r"`([^`]+)`", r"<code>\1</code>", o["value"])) for o in Q["options"]]
LINE = "int main() {\n    X x = 5;\n}"
assert cx.compiles("class X {\npublic:\n    X(int) {}\n};\n" + LINE)                               # a: a constructor
assert not cx.compiles("class X {\npublic:\n    X() {}\n    X& operator=(int) { return *this; }\n};\n" + LINE)  # b
assert not cx.compiles("class X {};\nX& operator=(X& x, int) { return x; }\n" + LINE)                  # c: not even legal
assert not cx.compiles("class X {};\n" + LINE)

# ---------------------------------------------------------------- stage pieces
code1 = cx.code("a", SRC1, tags={3: ("בנאי המרה", "ctor"), 5: ("int → Meter", "ctor"), 7: ("Meter(150)", "ctor"),
                                 8: ("Meter(80), ואז השמה", "assign"), 9: ("ההחזרה: Meter(40)", "ctor")}, size=26)
out1 = cx.outstrip("ao", OUT1)
xtab = ox.rewrite("x", [(LINES["a = 150"][0], LINES["a = 150"][1]), (LINES["a = 80"][0], LINES["a = 80"][1]),
                        (LINES["return"][0], LINES["return"][1])],
                  head=("משתמע: שגיאה עם explicit", "מפורש: תקין"), size=28)
code_x = cx.code("x0", "explicit Meter(int c) : cm(c) { ... }", numbers=False, size=30)
code_ex = cx.code("e", "X x = 5;", tags={1: ("אתחול, לא השמה", "copy")}, numbers=False, size=46)

MTR = "מִיטֶר"
A = L["a"]


# ---------------------------------------------------------------- scenes
title = Scene("title", "", [
    P("בסרטון הזה נלמד שבנאי עם פרמטר אחד הוא גם המרה: מהטיפוס של הפרמטר אל המחלקה."),
    P("נראה איפה ההמרה הזאת קורית לבד, ומה המילה explicit חוסמת.", say="נראה איפה ההמרה הזאת קורית לבד, ומה המילה אֶקְסְפְּלִיסִיט חוסמת."),
    P("ובסוף נפתור שאלה אמיתית ממבחן.", hold=0.4),
], stage='<div class="kicker">O05 · העמסת אופרטורים והמרות</div><h1>בנאי המרה ו-explicit</h1>'
         '<p>לזהות המרות אוטומטיות דרך בנאי, ולדעת מה explicit חוסם.</p>', layout="title")

ex1 = Scene("ex1", "המרה בלי לבקש", [
    P("המבנה <code>Meter</code> שומר אורך בסנטימטרים, והבנאי שלו מקבל <code>int</code> ומדפיס אותו.",
      say=f"המבנה {MTR} שומר אורך בסנטימטרים, והבנאי שלו מקבל אִינְט, ומדפיס אותו.", do=show("a", "a-hl3", "a-t3")),
    P("בנאי שאפשר לקרוא לו עם ארגומנט אחד מגדיר גם המרה אוטומטית: מ-<code>int</code> ל-<code>Meter</code>.",
      say=f"בנאי שאפשר לקרוא לו עם ארגומנט אחד מגדיר גם המרה אוטומטית: מאִינְט ל{MTR}.", do=show("a1-c")),
    P("נראה שלושה מקומות שבהם הקומפיילר קורא לו בעצמו, בלי שכתבנו את שמו.", do=hide("a-hl3") + show("ao"), hold=0.2),
    P("<code>Meter a = 150;</code> מאתחל אובייקט חדש ממספר. הבנאי נקרא, ומודפס <code>M150</code>.",
      say=f"{MTR} {A} שווה מאה חמישים: מאתחל אובייקט חדש ממספר. הבנאי נקרא, ומודפס אֶם מאה חמישים.",
      do=show("a-hl7", "a-t7", "ao-o0")),
    P("<code>a = 80;</code> היא השמה. כדי להשתמש בהשמה של <code>Meter</code>, קודם נבנה <code>Meter</code> זמני משמונים.",
      say=f"{A} שווה שמונים היא השמה. כדי להשתמש בהשמה של {MTR}, קודם נבנה {MTR} זמני משמונים.",
      do=hide("a-hl7") + show("a-hl8", "a-t8", "ao-o1")),
    P("והשלישי: <code>half</code> מחזירה <code>Meter</code>, אבל הביטוי ב-<code>return</code> הוא מספר שלם.",
      say=f"והשלישי: הפונקציה הַאף מחזירה {MTR}, אבל הביטוי ברִיטֶרְן הוא מספר שלם.",
      do=hide("a-hl8") + show("a-hl5", "a-t5")),
    P("<code>a</code> כבר שמונים, אז מוחזר ארבעים, והוא מומר ל-<code>Meter</code> דרך הבנאי: <code>M40</code>.",
      say=f"{A} כבר שווה שמונים, אז מוחזר ארבעים, והוא מומר ל{MTR} דרך הבנאי.",
      do=hide("a-hl5") + show("a-hl9", "a-t9", "ao-o2")),
    P("ובסוף מודפס ארבעים. שלוש קריאות לבנאי, ואף אחת לא כתובה במפורש.", do=hide("a-hl9") + show("ao-o3"), hold=0.4),
], stage=f'<div class="cx-stack">{code1}{out1}</div>',
   panel=st.card("a1-c", "rule", "🔑 בנאי עם ארגומנט אחד = המרה אוטומטית אל המחלקה"))

ex2 = Scene("ex2", "explicit", [
    P("לפעמים ההמרה הזאת לא רצויה: מספר בודד הופך בשקט לאורך, ואולי התכוונו למשהו אחר.", do=show("x0")),
    P("המילה <code>explicit</code> לפני הבנאי מבטלת את ההמרה האוטומטית.",
      say="המילה אֶקְסְפְּלִיסִיט לפני הבנאי מבטלת את ההמרה האוטומטית.", do=show("b1-c")),
    P("הבנאי עדיין קיים, אבל עכשיו אפשר לקרוא לו רק במפורש.", hold=0.2),
    P("<code>Meter a = 150;</code> כבר לא מתקמפל. במקומו כותבים <code>Meter a(150);</code>",
      say=f"{MTR} {A} שווה מאה חמישים כבר לא מתקמפל. במקומו כותבים {MTR} {A}, ובסוגריים מאה חמישים.",
      do=show("x-r0", "x-c0")),
    P("ההשמה <code>a = 80;</code> נכשלת גם היא. כותבים <code>a = Meter(80);</code>",
      say=f"ההשמה {A} שווה שמונים נכשלת גם היא. כותבים {A} שווה {MTR} של שמונים.", do=show("x-r1", "x-c1")),
    P("וגם <code>return</code> של מספר נכשל. צריך לבנות את ה-<code>Meter</code> בעצמנו.",
      say=f"וגם רִיטֶרְן של מספר נכשל. צריך לבנות את ה{MTR} בעצמנו.", do=show("x-r2", "x-c2"), hold=0.3),
    P("בדקנו כל שורה לחוד: כל אחת מהשלוש נכשלת עם explicit, והגרסה המפורשת מדפיסה בדיוק את אותו פלט.",
      say="בדקנו כל שורה לחוד: כל אחת מהשלוש נכשלת עם אֶקְסְפְּלִיסִיט, והגרסה המפורשת מדפיסה בדיוק את אותו פלט.",
      do=show("b2-c"), hold=0.4),
], stage=f'<div class="cx-stack"><div id="x0">{code_x}</div>{xtab}</div>',
   panel=st.card("b1-c", "rule", "🔑 <code>explicit</code>: אין המרה אוטומטית")
         + st.card("b2-c", "ex", "הבנאי נשאר: <code>Meter a(150)</code>, <code>Meter(80)</code>"))

exam = Scene("exam", "שאלה ממבחן", [
    P("שאלה ממבחן: מה צריך לעשות כדי שהשורה <code>X x = 5;</code> תעבור קומפילציה?",
      say="שאלה ממבחן: מה צריך לעשות כדי שהשורה אִקְס אִקְס שווה חמש תעבור קומפילציה?", do=show("e")),
    P("יש כאן סימן שוויון, ולכן מפתה לחשוב על אופרטור השמה. זו המלכודת.", do=show("e1-c")),
    P("השורה מצהירה על משתנה חדש. זה אתחול, לא השמה, ובאתחול נקרא בנאי.", do=show("e-hl1", "e-t1")),
    P("והבנאי צריך לקבל את המספר חמש: בנאי המרה מ-<code>int</code>, בלי <code>explicit</code>.",
      say="והבנאי צריך לקבל את המספר חמש: בנאי המרה מאִינְט, בלי אֶקְסְפְּלִיסִיט.", do=show("q-ok-a"), hold=0.3),
    P("אופרטור השמה בתוך המחלקה לא עוזר: הוא נקרא רק על אובייקט שכבר קיים.", do=show("q-x-b")),
    P("ואופרטור השמה מחוץ למחלקה בכלל אסור. השמה חייבת להיות פונקציה חברה.", do=show("q-x-c")),
    P("בדקנו בקומפיילר: רק הגרסה עם הבנאי מתקמפלת. התשובה: להגדיר בנאי במחלקה.",
      do=hide("e-hl1") + show("q-x-d", "e2-c"), hold=0.5),
], stage=f'<div class="cx-stack">{code_ex}'
         + st.card("e1-c", "trap", "⚠️ סימן שוויון בהצהרה הוא אתחול, לא השמה")
         + st.card("e2-c", "rule", "🔑 <code>X x = 5;</code> צריך בנאי <code>X(int)</code> שאינו <code>explicit</code>")
         + '</div>',
   panel=f'<div class="qstem"><span class="qid">{Q["id"]}</span>בתכנית מוגדרת מחלקה <code>X</code>. מה צריך לעשות '
         f'כדי שהשורה תעבור קומפילציה?</div>' + st.options("q", OPTS))

recap = Scene("recap", "סיכום", [
    P("לסיכום: בנאי עם ארגומנט אחד ממיר אוטומטית מהטיפוס של הארגומנט אל המחלקה.", do=show("r-1")),
    P("ההמרה קורית באתחול עם שוויון, בהשמה, בהעברה לפונקציה ובהחזרה ממנה.", do=show("r-2")),
    P("explicit מבטל את ההמרה האוטומטית, והבנאי נשאר זמין לקריאה מפורשת.",
      say="אֶקְסְפְּלִיסִיט מבטל את ההמרה האוטומטית, והבנאי נשאר זמין לקריאה מפורשת.", do=show("r-3")),
    P("ושורה כמו <code>X x = 5;</code> היא אתחול, ולכן היא צריכה בנאי. נתראה ברמה הבאה.",
      say="ושורה כמו אִקְס אִקְס שווה חמש היא אתחול, ולכן היא צריכה בנאי. נתראה ברמה הבאה.", do=show("r-4"), hold=0.6),
], stage=f'<div class="cx-stack">{cx.code("r", "Meter a = 150;   // Meter(150)", numbers=False, size=38)}</div>',
   panel=st.card("r-1", "rule", "🔑 <code>X(int)</code>: המרה מ-<code>int</code> אל <code>X</code>")
         + st.card("r-2", "ex", "אתחול, השמה, פרמטר, <code>return</code>")
         + st.card("r-3", "rule", "🔑 <code>explicit</code>: רק קריאה מפורשת")
         + st.card("r-4", "trap", "⚠️ <code>X x = 5;</code> הוא אתחול: בנאי, לא השמה"))

VIDEO = Video("O05", "operators", "בנאי המרה ו-explicit", [title, ex1, ex2, exam, recap], bank={"18A-B-Q8": "a"})
