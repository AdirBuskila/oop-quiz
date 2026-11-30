# -*- coding: utf-8 -*-
"""O06 · אופרטורי המרה — video script (build: tools/video/vid.py O06).

Source: courses/operators/C06.js (lesson + goal). Exam anchor: 24B-B-Q2 (class YARD: `yard(float l)` is not a
constructor, and `float operator float()` gives a conversion operator a return type: 2 error lines; key c), which no
guided quiz uses. Twin check: not the boss 21B-A-Q7 (A(int) + operator int, 0 errors) nor 22B-B-Q15 (operator A()
in B, 1 error); SAMP-18-Q6 / 19A-C-Q2 (int n = x) are not used.
Avoided on purpose: the five C06 quiz items (M(3.9) with int n = m and m + 1; what to add to Temp for double d = t;
which line fails with explicit operator bool; cout << s through operator int returning n * 2; which declaration of
operator int is valid), and every C07 boss item.
Worked examples use a new struct Grade (points out of 100, read as a grade out of 10): operator double() const used in
an initialization, a call and a comparison; then `explicit operator double()` (those three fail, the casts work); and
the const trap (a non-const operator cannot convert a const Grade).
Every output and compile verdict below comes from clang++ (w_code, cached in videos/cpp_cache/).
"""
from vid import P, Scene, Video, show, hide, BANK
import re
import stage as st
import w_code as cx
import w_operators as ox
from w_code import LET as L

# ---------------------------------------------------------------- programs (verified)
SRC1 = """struct Grade {
    int pts;
    Grade(int p) : pts(p) {}
    operator double() const { return pts / 10.0; }
};
void show(double x) { cout << x << " "; }
int main() {
    Grade g(87);
    double d = g;
    show(d);
    show(g);
    if (g > 8.5) cout << "pass";
}"""
OUT1 = cx.run(SRC1).split()
assert OUT1 == ["8.7", "8.7", "pass"]
assert cx.run(SRC1.replace("double d = g;", "double d = g.operator double();")) == cx.run(SRC1)
# a return type before `operator` is not allowed
assert not cx.compiles(SRC1.replace("    operator double() const", "    double operator double() const"))

EXPL = SRC1.replace("    operator double() const", "    explicit operator double() const")
IMPL = {"init": ("double d = g;", "double d = double(g);"), "call": ("show(g);", "show(static_cast<double>(g));"),
        "cmp": ("if (g > 8.5)", "if (double(g) > 8.5)")}
FIXED = EXPL
for k, (bad, good) in IMPL.items():
    one = EXPL
    for k2, (b2, g2) in IMPL.items():
        if k2 != k:
            one = one.replace(b2, g2)
    assert not cx.compiles(one), k                       # each implicit use fails on its own
    FIXED = FIXED.replace(bad, good)
assert cx.run(FIXED) == cx.run(SRC1)

CONST = """struct Grade {
    int pts;
    Grade(int p) : pts(p) {}
    operator double() { return pts / 10.0; }
};
int main() {
    const Grade top(100);
    double t = top;
}"""
assert not cx.compiles(CONST)
assert cx.compiles(CONST.replace("operator double() {", "operator double() const {"))

# exam 24B-B-Q2
Q = BANK["24B-B-Q2"]
assert Q["correctId"] == "c" and [o["value"] for o in Q["options"]][2] == "2"
EX = re.search(r"```cpp\n(.*?)\n```", Q["question"], re.S).group(1)
ERR = cx.errors(EX + "\nint main() {}")
ERR_LINES = sorted({int(e.split(":")[0]) - 4 for e in ERR})        # PRE adds 4 lines
assert ERR_LINES == [6, 10], ERR
assert EX.split("\n")[5].strip() == "yard(float l)" and EX.split("\n")[9].strip() == "float operator float()"
# fixing the two lines makes the class compile
FIX = EX.replace("yard(float l)", "YARD(float l)").replace("float operator float()", "operator float()")
assert cx.compiles(FIX + "\nint main() {\n    YARD y(2.5f);\n    float f = y;\n}")
OPTS = [(o["id"], o["value"]) for o in Q["options"]]

# ---------------------------------------------------------------- stage pieces
dirs = ox.rewrite("i", [("int → Grade", "Grade(int p)", "בנאי"), ("Grade → double", "operator double() const", "אופרטור המרה")],
                  head=("הכיוון", "מה כותבים"), size=34)
code1 = cx.code("a", SRC1, tags={4: ("אין טיפוס החזרה", "ok"), 9: ("Grade → double", "ctor"),
                                 11: ("show(double(g))", "ctor"), 12: ("8.7 > 8.5", "ctor")}, size=26)
out1 = cx.outstrip("ao", OUT1)
xtab = ox.rewrite("x", [(IMPL["init"][0], IMPL["init"][1]), (IMPL["call"][0], IMPL["call"][1]),
                        (IMPL["cmp"][0], IMPL["cmp"][1])], head=("משתמע: שגיאה", "מפורש: תקין"), size=27)
code_xp = cx.code("x0", "explicit operator double() const { ... }", numbers=False, size=30)
code_c = cx.code("c", CONST, tags={4: ("בלי const", "bad"), 8: ("שגיאה", "bad")}, size=28)
code_ex = cx.code("e", EX, tags={6: ("YARD ≠ yard", "bad"), 10: ("טיפוס החזרה אסור", "bad")}, size=27)

GRD, DBL = "גְרֵייד", "דַאבֶּל"
G = L["g"]


# ---------------------------------------------------------------- scenes
title = Scene("title", "", [
    P("בסרטון הזה נלמד להמיר אובייקט של המחלקה שלנו לטיפוס אחר, כמו מספר."),
    P("נכתוב אופרטור המרה, ונראה מה המילה explicit משנה בו.", say="נכתוב אופרטור המרה, ונראה מה המילה אֶקְסְפְּלִיסִיט משנה בו."),
    P("ובסוף נפתור שאלה אמיתית ממבחן.", hold=0.4),
], stage='<div class="kicker">O06 · העמסת אופרטורים והמרות</div><h1>אופרטורי המרה</h1>'
         '<p>להגדיר המרה מהמחלקה אל טיפוס אחר, ולהבין מה explicit operator משנה.</p>', layout="title")

idea = Scene("idea", "שני כיוונים", [
    P("ברמה הקודמת ראינו המרה אל המחלקה: בנאי שמקבל ארגומנט אחד.", do=show("i-r0", "i-c0")),
    P("עכשיו הכיוון ההפוך: מהמחלקה החוצה, למשל ל-<code>double</code>.",
      say=f"עכשיו הכיוון ההפוך: מהמחלקה החוצה, למשל ל{DBL}.", do=show("i-r1")),
    P("את המחלקה <code>double</code> אנחנו לא כותבים, ולכן גם את ההמרה הזאת כותבים במחלקה שלנו.",
      say=f"את הטיפוס {DBL} אנחנו לא כותבים, ולכן גם את ההמרה הזאת כותבים במחלקה שלנו.", do=show("i-1")),
    P("זו פונקציה חברה בשם <code>operator double</code>. הטיפוס שאליו ממירים הוא חלק מהשם.",
      say=f"זו פונקציה חברה בשם אופרטור {DBL}. הטיפוס שאליו ממירים הוא חלק מהשם.", do=show("i-c1")),
    P("ולכן אין לה טיפוס החזרה לפני השם, ואין לה פרמטרים. היא מחזירה תמיד את הטיפוס שבשם.",
      do=show("i-2"), hold=0.4),
], stage=f'<div class="cx-stack">{dirs}</div>',
   panel=st.card("i-1", "rule", "🔑 לכיוון החוצה: <code>operator T()</code> בתוך המחלקה שלנו")
         + st.card("i-2", "trap", "⚠️ אין טיפוס החזרה לפני <code>operator</code>, ואין פרמטרים"))

ex1 = Scene("ex1", "ההמרה בפעולה", [
    P("המבנה <code>Grade</code> שומר נקודות מתוך מאה, וההמרה ל-<code>double</code> נותנת ציון מתוך עשר.",
      say=f"המבנה {GRD} שומר נקודות מתוך מאה, וההמרה ל{DBL} נותנת ציון מתוך עשר.", do=show("a", "a-hl4", "a-t4")),
    P("שימו לב גם ל-<code>const</code>: ההמרה לא משנה את האובייקט. עוד מעט נראה למה זה חשוב.",
      say="שימו לב גם לקוֹנְסְט: ההמרה לא משנה את האובייקט. עוד מעט נראה למה זה חשוב.", hold=0.2),
    P("<code>double d = g;</code> צריך <code>double</code>, ויש לו <code>Grade</code>. הקומפיילר קורא לאופרטור ההמרה.",
      say=f"{DBL} {L['d']} שווה {G}: צריך {DBL}, ויש לו {GRD}. הקומפיילר קורא לאופרטור ההמרה.",
      do=hide("a-hl4") + show("a-hl9", "a-t9", "ao")),
    P("<code>d</code> מקבל שמונה נקודה שבע, והפונקציה <code>show</code> מדפיסה אותו.",
      say=f"{L['d']} מקבל שמונה נקודה שבע, והפונקציה שׁוֹאוּ מדפיסה אותו.",
      do=hide("a-hl9") + show("a-hl10", "ao-o0")),
    P("<code>show(g)</code>: הפונקציה מקבלת <code>double</code>, ולכן <code>g</code> מומר בדרך. שוב שמונה נקודה שבע.",
      say=f"שׁוֹאוּ של {G}: הפונקציה מקבלת {DBL}, ולכן {G} מומר בדרך. שוב שמונה נקודה שבע.",
      do=hide("a-hl10") + show("a-hl11", "a-t11", "ao-o1")),
    P("וגם בהשוואה: ל-<code>Grade</code> אין אופרטור גדול מ, אז הוא מומר, ומשווים שני מספרים.",
      say=f"וגם בהשוואה: ל{GRD} אין אופרטור גדול מ, אז הוא מומר, ומשווים שני מספרים.",
      do=hide("a-hl11") + show("a-hl12", "a-t12")),
    P("שמונה נקודה שבע גדול משמונה וחצי, ולכן מודפס <code>pass</code>.",
      say="שמונה נקודה שבע גדול משמונה וחצי, ולכן מודפס פָּאס.", do=show("ao-o2"), hold=0.3),
    P("אופרטור המרה רגיל פועל בכל מקום שבו צריך <code>double</code> ויש <code>Grade</code>.",
      say=f"אופרטור המרה רגיל פועל בכל מקום שבו צריך {DBL}, ויש {GRD}.", do=hide("a-hl12") + show("a1-c"), hold=0.4),
], stage=f'<div class="cx-stack">{code1}{out1}</div>',
   panel=st.card("a1-c", "rule", "🔑 צריך <code>double</code> ויש <code>Grade</code>: ההמרה נקראת לבד"))

ex2 = Scene("ex2", "explicit operator", [
    P("כמו בבנאי, אפשר לכתוב <code>explicit</code> גם לפני אופרטור המרה.",
      say="כמו בבנאי, אפשר לכתוב אֶקְסְפְּלִיסִיט גם לפני אופרטור המרה.", do=show("x0")),
    P("אז ההמרה לא קורית לבד. שלושת השימושים שראינו נכשלים בקומפילציה, כל אחד מהם.",
      do=show("x-r0", "x-r1", "x-r2")),
    P("ההמרה עדיין קיימת, אבל צריך לבקש אותה במפורש: <code>double(g)</code>, או <code>static_cast</code>.",
      say=f"ההמרה עדיין קיימת, אבל צריך לבקש אותה במפורש: {DBL} של {G}, או סְטָטִיק קָאסְט.",
      do=show("x-c0", "x-c1", "x-c2")),
    P("עם הכתיבה המפורשת התכנית מדפיסה בדיוק את אותו פלט.", do=show("b1-c"), hold=0.4),
], stage=f'<div class="cx-stack"><div id="x0">{code_xp}</div>{xtab}</div>',
   panel=st.card("b1-c", "rule", "🔑 <code>explicit operator</code>: רק המרה מפורשת"))

trap = Scene("trap", "מלכודת: const", [
    P("ועכשיו המלכודת שהבטחנו. כאן שכחנו את <code>const</code> באופרטור ההמרה.",
      say="ועכשיו המלכודת שהבטחנו. כאן שכחנו את הקוֹנְסְט באופרטור ההמרה.", do=show("c", "c-hl4", "c-t4")),
    P("והאובייקט <code>top</code> הוא קבוע. על אובייקט קבוע מותר לקרוא רק לפונקציות <code>const</code>.",
      say="והאובייקט טוֹפּ הוא קבוע. על אובייקט קבוע מותר לקרוא רק לפונקציות קוֹנְסְט.", do=hide("c-hl4") + show("c-hl7")),
    P("לכן ההמרה בשורה האחרונה היא שגיאת קומפילציה, למרות שאופרטור ההמרה קיים.",
      do=hide("c-hl7") + show("c-hl8", "c-t8")),
    P("מוסיפים <code>const</code>, והשורה מתקמפלת. המרה לא אמורה לשנות את האובייקט, אז תמיד כותבים אותו.",
      say="מוסיפים קוֹנְסְט, והשורה מתקמפלת. המרה לא אמורה לשנות את האובייקט, אז תמיד כותבים אותו.",
      do=hide("c-hl8") + show("c1-c"), hold=0.4),
], stage=f'<div class="cx-stack">{code_c}</div>',
   panel=st.card("c1-c", "trap", "⚠️ <code>operator double() const</code>: בלי <code>const</code> אין המרה לאובייקט קבוע"))

exam = Scene("exam", "שאלה ממבחן", [
    P("שאלה ממבחן: בכמה שורות בהכרזה של המחלקה הזאת יש שגיאות?", do=show("e")),
    P("נעבור על השורות. שם המחלקה הוא <code>YARD</code>, באותיות גדולות.",
      say="נעבור על השורות. שם המחלקה הוא יַארְד, באותיות גדולות.", do=show("e-hl1")),
    P("השורה <code>yard(float l)</code> נראית כמו בנאי, אבל היא באותיות קטנות, ובשפה הזאת זה שם אחר.",
      say="השורה הבאה נראית כמו בנאי, אבל השם שלה כתוב באותיות קטנות, ובשפה הזאת זה שם אחר.",
      do=hide("e-hl1") + show("e-hl6")),
    P("אז זו פונקציה רגילה בלי טיפוס החזרה, וזו שגיאה. שורה אחת.", do=show("e-t6"), hold=0.2),
    P("ועכשיו <code>float operator float()</code>: זה אופרטור המרה, עם טיפוס החזרה לפני המילה <code>operator</code>.",
      say="ועכשיו פְלוֹט אופרטור פְלוֹט: זה אופרטור המרה, עם טיפוס החזרה לפני המילה אופרטור.",
      do=hide("e-hl6") + show("e-hl10")),
    P("ולאופרטור המרה אסור לכתוב טיפוס החזרה. זו השגיאה השנייה.", do=show("e-t10"), hold=0.2),
    P("השאר תקין: גם הגוף שמחזיר את האורך. שתי שורות עם שגיאות, וכך גם דיווח הקומפיילר.",
      do=hide("e-hl10") + show("q-ok-c")),
    P("מי שענה אחת זיהה רק אחת מהשתיים. ואחרי שמתקנים את שתי השורות, המחלקה מתקמפלת.",
      do=show("q-x-a", "q-x-b", "q-x-d"), hold=0.5),
], stage=f'<div class="cx-stack">{code_ex}</div>',
   panel=f'<div class="qstem"><span class="qid">{Q["id"]}</span>להלן הכרזה של מחלקה. בכמה שורות יש שגיאות בהכרזה '
         f'זו?</div>' + st.options("q", OPTS))

recap = Scene("recap", "סיכום", [
    P("לסיכום: המרה אל המחלקה כותבים כבנאי, והמרה מהמחלקה החוצה כאופרטור המרה.", do=show("r-1", "r-r0", "r-c0")),
    P("אופרטור המרה נכתב בלי טיפוס החזרה ובלי פרמטרים: הטיפוס הוא חלק מהשם.", do=show("r-2")),
    P("explicit גורם לכך שההמרה תקרה רק כשמבקשים אותה במפורש.",
      say="אֶקְסְפְּלִיסִיט גורם לכך שההמרה תקרה רק כשמבקשים אותה במפורש.", do=show("r-3")),
    P("ואל תשכחו את <code>const</code>, כדי שגם אובייקט קבוע יוכל לעבור המרה. נתראה ברמה הבאה.",
      say="ואל תשכחו את הקוֹנְסְט, כדי שגם אובייקט קבוע יוכל לעבור המרה. נתראה ברמה הבאה.", do=show("r-4"), hold=0.6),
], stage=f'<div class="cx-stack">{ox.rewrite("r", [("Grade → double", "operator double() const")], head=("הכיוון", "מה כותבים"), size=36)}</div>',
   panel=st.card("r-1", "rule", "🔑 אל המחלקה: בנאי. החוצה: <code>operator T()</code>")
         + st.card("r-2", "trap", "⚠️ אין טיפוס החזרה ואין פרמטרים")
         + st.card("r-3", "ex", "<code>explicit</code>: <code>double(g)</code> או <code>static_cast</code>")
         + st.card("r-4", "ex", "<code>const</code>: גם לאובייקט קבוע"))

VIDEO = Video("O06", "operators", "אופרטורי המרה", [title, idea, ex1, ex2, trap, exam, recap], bank={"24B-B-Q2": "c"})
