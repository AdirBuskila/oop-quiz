# -*- coding: utf-8 -*-
"""V06 · שם מלא ומגבלות — video script (build: tools/video/vid.py V06).

Source: courses/virtual/C06.js (lesson + goal). Exam anchor: 22B-A-Q11 (Y : X with a member X Xy; y1.X::f() with a
qualified name; with the construction and destruction around it: 8048408), which no guided quiz uses.
Changed from the plan on purpose: the plan's 21B-B-Q9 ("which function cannot be virtual: the constructor") has the
same question and answer as the level quiz C06-Q3, so solving it would answer a quiz item.
Avoided on purpose: the C06 quiz programs (p->A::f(); X/Y/Z with p->X::f / p->Y::f; Shape::twice with slicing; the
"when may s->draw() vary" question), the other virtual-course quizzes and the C07 boss items.
Worked examples use new classes Logger / FileLogger (a qualified call through a Logger*, and the rule that the named
class must be the pointer's own class or one of its bases), then compile tests of what may be virtual.
Every output and compile verdict below comes from clang++ (w_code.run / compiles, cached in videos/cpp_cache/).
"""
from vid import P, Scene, Video, show, hide, BANK
import re
import stage as st
import w_code as cx
from w_code import LET as L


def ln(src, needle):
    hits = [i + 1 for i, s in enumerate(src.split("\n")) if needle in s]
    assert len(hits) == 1, (needle, hits)
    return hits[0]


# ---------------------------------------------------------------- programs (verified)
SRC1 = """struct Logger {
    virtual void log() { cout << "L "; }
};
struct FileLogger : Logger {
    void log() { cout << "F "; }
};
int main() {
    Logger* p = new FileLogger;
    p->log();
    p->Logger::log();
}"""
OUT1 = cx.run(SRC1).split()
assert OUT1 == ["F", "L"]
BAD1 = SRC1.replace("    p->Logger::log();", "    p->FileLogger::log();")
assert not cx.compiles(BAD1)                         # FileLogger is not Logger or a base of it
assert cx.run(SRC1.replace("Logger* p = new FileLogger;", "FileLogger* p = new FileLogger;")
              .replace("    p->Logger::log();", "    p->Logger::log();\n    p->FileLogger::log();")).split() == ["F", "L", "F"]
L1 = {k: ln(SRC1, k) for k in ("p->log();", "p->Logger::log();")}

TESTS = [  # (member line, compiles?)
    ("virtual T() {}", False),
    ("virtual static void s() {}", False),
    ("virtual ~T() {}", True),
    ("virtual int get() const { return 0; }", True),
]
for line, ok in TESTS:
    assert cx.compiles("struct T {\n    " + line + "\n};\nint main() { }") == ok, line
CAN = "struct T {\n" + "\n".join("    " + t for t, _ in TESTS) + "\n};"
LC = {t: i + 2 for i, (t, _) in enumerate(TESTS)}

# exam 22B-A-Q11
Q = BANK["22B-A-Q11"]
EXQ = re.search(r"```cpp\n(.*?)\n```", Q["question"], re.S).group(1)
EX = """class X {
public:
     X(int i = 0) : nx(i) { cout << nx; }
     virtual ~X() { cout << nx; }
     int nx;
     virtual void f() { cout << nx; }
};
class Y : public X {
public:
     Y(int i=0, int j=0) : ny(i), X(j) { cout << ny; }
     ~Y() { cout << ny; }
     int ny;
     X Xy;
     void f() { X::f();   cout << nx << Xy.nx; }
};
int main() {
     Y y1(4, 8);
     y1.X::f();
}"""
assert EX.strip() == EXQ.strip(), "the exam code is shown as is"
OUT_EX = cx.run(EX)
assert OUT_EX == "8048408"
assert Q["correctId"] == "a" and {o["id"]: o["value"] for o in Q["options"]}["a"] == "`8048408`"
# the pieces: construction 804, the qualified call 8, destruction 408
assert cx.run(EX.replace("     y1.X::f();\n", "     cout << '|';\n")) == "804|408"
# without the qualifier the call is virtual-free anyway (y1 is a Y object) and runs Y::f: X::f, nx, Xy.nx -> 880
assert cx.run(EX.replace("y1.X::f();", "y1.f();")) == "804" + "880" + "408"
OPTS = [(o["id"], o["value"].replace("`", "") if not o["value"].startswith("`") else f'<code>{o["value"].strip("`")}</code>')
        for o in Q["options"]]
E = {k: ln(EX, k) for k in ("Y(int i=0", "X Xy;", "Y y1(4, 8);", "y1.X::f();", "virtual ~X()", "~Y()",
                            "X(int i = 0)", "virtual void f()")}

# ---------------------------------------------------------------- stage pieces
code1 = cx.code("a", SRC1, size=30, tags={L1["p->log();"]: ("FileLogger::log", "ok"),
                                          L1["p->Logger::log();"]: ("Logger::log", "none")})
out1 = cx.outstrip("ao", OUT1)
code_can = cx.code("b", CAN, size=30, tags={LC[t]: ("שגיאה", "bad") if not ok else ("תקין", "ok") for t, ok in TESTS})
code_ex = cx.code("e", EX, size=23, tags={E["Y y1(4, 8);"]: ("804", "ctor"), E["y1.X::f();"]: ("8", "ok")})
out_ex = cx.outstrip("eo", list(OUT_EX))
QUAL = "p->f();          // by the real object\np->Base::f();    // always Base::f"
code_idea = cx.code("i", QUAL, numbers=False, size=34)

LOG, FLOG = "לוֹגֶר", "פַייל לוֹגֶר"


# ---------------------------------------------------------------- scenes
title = Scene("title", "", [
    P("בסרטון הזה נלמד לבחור בעצמנו גרסה מסוימת של פונקציה וירטואלית, בעזרת שם מלא."),
    P("ונבדוק מה בכלל מותר להגדיר כוירטואלי, ומה לא."),
    P("ובסוף נפתור שאלה אמיתית ממבחן, שמשלבת שם מלא עם בנייה והריסה.", hold=0.4),
], stage='<div class="kicker">V06 · פונקציות וירטואליות ופולימורפיזם</div><h1>שם מלא ומגבלות</h1>'
         '<p>להפעיל גרסה מסוימת בשם מלא ולדעת מה אפשר להפוך לוירטואלי.</p>', layout="title")

idea = Scene("idea", "הרעיון", [
    P("קריאה וירטואלית רגילה מחפשת את הגרסה לפי האובייקט האמיתי, בזמן ריצה.", do=show("i", "i-hl1")),
    P("איך? לכל מחלקה עם פונקציה וירטואלית יש **טבלה וירטואלית**, עם הכתובות של הגרסאות שלה.", do=show("i-c1")),
    P("ובכל אובייקט שלה יש מצביע נסתר לטבלה של המחלקה שלו. הקריאה פשוט מחפשת שם.", hold=0.2),
    P("אבל כשכותבים לפני שם הפונקציה את שם המחלקה ושני נקודתיים, זה **שם מלא**.",
      do=hide("i-hl1") + show("i-hl2")),
    P("שם מלא מדלג על הטבלה. הקומפיילר מפעיל ישירות את הגרסה של המחלקה שנכתבה, בלי לשאול מה האובייקט.",
      do=show("i-c2"), hold=0.4),
], stage=f'<div class="cx-stack">{code_idea}</div>',
   panel=st.card("i-c1", "ex", "טבלה וירטואלית לכל מחלקה, ומצביע נסתר אליה בכל אובייקט")
         + st.card("i-c2", "rule", "🔑 <code>Base::f()</code> = בלי חיפוש בטבלה: בדיוק הגרסה של <code>Base</code>"))

ex1 = Scene("ex1", "שם מלא", [
    P("<code>FileLogger</code> דורסת את <code>log</code>. <code>p</code> מוצהר <code>Logger*</code>, ומצביע על אובייקט שלה.",
      say=f"{FLOG} דורסת את הפונקציה לוֹג. {L['p']} מוצהר מצביע ל{LOG}, ומצביע על אובייקט שלה.", do=show("a", "ao")),
    P("<code>p->log()</code>: וירטואלית, אז לפי האובייקט האמיתי. מודפס <code>F</code>.",
      say=f"לוֹג דרך {L['p']}: וירטואלית, אז לפי האובייקט האמיתי. מודפס {L['f']}.",
      do=show(f"a-hl{L1['p->log();']}", f"a-t{L1['p->log();']}", "ao-o0")),
    P("<code>p->Logger::log()</code>: שם מלא. רצה בדיוק הגרסה של <code>Logger</code>, ומודפס <code>L</code>.",
      say=f"לוֹג עם השם המלא של {LOG}: רצה בדיוק הגרסה של {LOG}, ומודפס {L['l']}.",
      do=hide(f"a-hl{L1['p->log();']}") + show(f"a-hl{L1['p->Logger::log();']}", f"a-t{L1['p->Logger::log();']}", "ao-o1")),
    P("אותו מצביע, אותו אובייקט, ושתי גרסאות שונות. השם המלא ביטל את הבחירה בזמן ריצה.", do=show("a1-c"), hold=0.3),
    P("ואפשר לכתוב <code>p->FileLogger::log()</code>? כאן לא: זו שגיאת קומפילציה.",
      say=f"ואפשר לכתוב שם מלא של {FLOG}, דרך {L['p']}? כאן לא: זו שגיאת קומפילציה.",
      do=hide(f"a-hl{L1['p->Logger::log();']}")),
    P("השם המלא נבדק בקומפילציה, מול הטיפוס המוצהר. מותר לנקוב רק במחלקה של המצביע, או באחת המחלקות שמעליה.",
      do=show("a2-c")),
    P("הקומפיילר לא יודע שהאובייקט הוא <code>FileLogger</code>. עם מצביע מטיפוס <code>FileLogger*</code>, זה היה עובד.",
      say=f"הקומפיילר לא יודע שהאובייקט הוא {FLOG}. עם מצביע מטיפוס {FLOG}, זה היה עובד.", hold=0.4),
], stage=f'<div class="cx-stack">{code1}{out1}</div>',
   panel=st.card("a1-c", "rule", "🔑 שם מלא = הגרסה שנכתבה, בלי קשר לאובייקט")
         + st.card("a2-c", "trap", "⚠️ מותר לנקוב רק במחלקה המוצהרת או במחלקות שמעליה"))

ex2 = Scene("ex2", "מה יכול להיות וירטואלי", [
    P("עכשיו נבדוק מה מותר להגדיר כוירטואלי. נותנים לקומפיילר ארבע הצהרות.", do=show("b")),
    P("בנאי וירטואלי: שגיאה. וירטואליות בוחרת לפי האובייקט האמיתי, ובזמן שהבנאי רץ, האובייקט עוד בבנייה.",
      do=show(f"b-hl{LC['virtual T() {}']}", f"b-t{LC['virtual T() {}']}")),
    P("וכשכותבים <code>new</code>, כבר כותבים בדיוק איזה טיפוס לבנות. אין מה לבחור בזמן ריצה.",
      say="וכשכותבים ניו, כבר כותבים בדיוק איזה טיפוס לבנות. אין מה לבחור בזמן ריצה.", hold=0.2),
    P("פונקציה סטטית וירטואלית: גם שגיאה. סטטית לא שייכת לאף אובייקט, אז אין אובייקט שאפשר לחפש בטבלה שלו.",
      do=hide(f"b-hl{LC['virtual T() {}']}") + show(f"b-hl{LC['virtual static void s() {}']}", f"b-t{LC['virtual static void s() {}']}")),
    P("הורס וירטואלי: תקין, ובמחלקת אב אף רצוי, כמו שראינו ברמה הקודמת.",
      do=hide(f"b-hl{LC['virtual static void s() {}']}") + show(f"b-hl{LC['virtual ~T() {}']}", f"b-t{LC['virtual ~T() {}']}")),
    P("ופונקציה רגילה, גם עם קוֹנְסְט וגם עם ערך החזרה, יכולה להיות וירטואלית בלי בעיה.",
      do=hide(f"b-hl{LC['virtual ~T() {}']}") + show(f"b-hl{LC[TESTS[3][0]]}", f"b-t{LC[TESTS[3][0]]}")),
    P("הכלל: וירטואליות דורשת אובייקט קיים שאפשר לשאול מה הוא. בנאי וסטטית לא עומדים בזה.",
      do=hide(f"b-hl{LC[TESTS[3][0]]}") + show("b1-c"), hold=0.4),
], stage=f'<div class="cx-stack">{code_can}</div>',
   panel=st.card("b1-c", "rule", "🔑 צריך אובייקט קיים: בנאי וסטטית לא יכולים להיות וירטואליים"))

exam = Scene("exam", "שאלה ממבחן", [
    P("שאלה ממבחן: מה מדפיסה התכנית?", do=show("e", "eo")),
    P("קודם הבנייה של <code>y1</code>. האב <code>X</code> נבנה ראשון, תמיד, גם אם ברשימת האתחול הוא כתוב שני.",
      say="קודם הבנייה של וַואי אחת. האב, אִקְס, נבנה ראשון, תמיד, גם אם ברשימת האתחול הוא כתוב שני.",
      do=show(f"e-hl{E['Y y1(4, 8);']}", f"e-hl{E['Y(int i=0']}")),
    P("הוא מקבל 8, ומדפיס 8.", say="הוא מקבל שמונה, ומדפיס שמונה.", do=show("eo-o0")),
    P("אחר כך השדה <code>Xy</code>, שהוא אובייקט <code>X</code> שנבנה עם 0. מודפס 0.",
      say="אחר כך השדה אִקְס וַואי, שהוא אובייקט אִקְס שנבנה עם אפס. מודפס אפס.",
      do=hide(f"e-hl{E['Y(int i=0']}") + show(f"e-hl{E['X Xy;']}", "eo-o1")),
    P("ורק בסוף גוף הבנאי של <code>Y</code>, שמדפיס 4.", say="ורק בסוף גוף הבנאי של וַואי, שמדפיס ארבע.",
      do=hide(f"e-hl{E['X Xy;']}") + show(f"e-hl{E['Y(int i=0']}", "eo-o2", f"e-t{E['Y y1(4, 8);']}")),
    P("עכשיו <code>y1.X::f()</code>, עם שם מלא. ל-<code>Y</code> יש דריסה של <code>f</code>, אבל השם המלא מדלג עליה.",
      say="עכשיו אֶף, עם השם המלא של אִקְס. לוַואי יש דריסה של אֶף, אבל השם המלא מדלג עליה.",
      do=hide(f"e-hl{E['Y(int i=0']}", f"e-hl{E['Y y1(4, 8);']}") + show(f"e-hl{E['y1.X::f();']}", f"e-hl{E['virtual void f()']}")),
    P("רצה רק <code>X::f</code>, שמדפיסה את <code>nx</code> של <code>y1</code>, כלומר 8.",
      say="רצה רק הגרסה של אִקְס, שמדפיסה את השדה של האב בתוך וַואי אחת, כלומר שמונה.",
      do=show(f"e-t{E['y1.X::f();']}", "eo-o3", "e1-c")),
    P("בסוף <code>main</code> ההריסה, בסדר ההפוך: גוף ההורס של <code>Y</code> מדפיס 4.",
      say="בסוף הפונקציה הראשית ההריסה, בסדר ההפוך: גוף ההורס של וַואי מדפיס ארבע.",
      do=hide(f"e-hl{E['y1.X::f();']}", f"e-hl{E['virtual void f()']}") + show(f"e-hl{E['~Y()']}", "eo-o4")),
    P("אחריו השדה <code>Xy</code> נהרס ומדפיס 0, ובסוף האב מדפיס 8.",
      say="אחריו השדה אִקְס וַואי נהרס ומדפיס אפס, ובסוף האב מדפיס שמונה.",
      do=hide(f"e-hl{E['~Y()']}") + show(f"e-hl{E['virtual ~X()']}", "eo-o5", "eo-o6")),
    P("הפלט: <code>8048408</code>.", say="הפלט: שמונה, אפס, ארבע, שמונה, ארבע, אפס, שמונה.",
      do=hide(f"e-hl{E['virtual ~X()']}") + show("q-ok-a"), hold=0.3),
    P("שתי התשובות שמתחילות באפס בונות את השדה לפני האב. והקוד מתקמפל: שם מלא מותר, כי <code>X</code> היא אב של <code>Y</code>.",
      say="שתי התשובות שמתחילות באפס בונות את השדה לפני האב. והקוד מתקמפל: שם מלא מותר, כי אִקְס היא אב של וַואי.",
      do=show("q-x-b", "q-x-c", "q-x-d"), hold=0.5),
], stage=f'<div class="cx-stack">{code_ex}{out_ex}</div>',
   panel=f'<div class="qstem"><span class="qid">{Q["id"]}</span>מה מדפיסה התכנית הבאה?</div>'
         + st.options("q", OPTS)
         + st.card("e1-c", "rule", "🔑 <code>y1.X::f()</code>: רק <code>X::f</code>, בלי הדריסה"))

recap = Scene("recap", "סיכום", [
    P("לסיכום: קריאה וירטואלית מחפשת בטבלה של האובייקט. שם מלא מדלג על החיפוש.", do=show("r-1")),
    P("מותר לנקוב רק במחלקה המוצהרת, או במחלקות שמעליה.", do=show("r-2")),
    P("בנאי ופונקציה סטטית לא יכולים להיות וירטואליים, כי אין אובייקט קיים לשאול מה הוא.", do=show("r-3")),
    P("הורס ופונקציות רגילות יכולים, והורס של אב אף צריך. נתראה בשלב הבא.", do=show("r-4"), hold=0.6),
], stage=f'<div class="cx-stack">{cx.code("r", QUAL, numbers=False, size=34)}</div>',
   panel=st.card("r-1", "rule", "🔑 שם מלא = בלי בחירה בזמן ריצה")
         + st.card("r-2", "trap", "⚠️ רק המחלקה המוצהרת או מחלקות שמעליה")
         + st.card("r-3", "trap", "⚠️ בנאי וסטטית: לא וירטואליים")
         + st.card("r-4", "ex", "הורס ופונקציות רגילות: כן"))

VIDEO = Video("V06", "virtual", "שם מלא ומגבלות", [title, idea, ex1, ex2, exam, recap],
              bank={"22B-A-Q11": "a"})
