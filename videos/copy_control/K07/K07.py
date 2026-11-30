# -*- coding: utf-8 -*-
"""K07 · מבחן גמר: בנאי העתקה והשמה — boss walkthrough (build: tools/video/vid.py K07).

Source: courses/copy_control/C07.js (boss). Exam anchors: 24B-A-Q12 (copy constructor called twice), 22B-B-Q12
(non-copyable: both the copy constructor and operator= private) and 21B-A-Q19 (Record: more than 2 lines with
errors). None of them is a quiz or boss id.
Avoided on purpose: the boss items 19A-A-Q9, 19A-A-Q21, 23S-A-Q2, 23B-B-Q9, 25B-A-Q11 (no "assignment does not call
the copy constructor" verdict, no list of operator= declarations or of Point constructors), and every C01-C06 quiz
program. The two exam programs written with `void main()` (MSVC style) are compiled here with `int main()`; the
video says so. Every count and compile verdict comes from clang++ (w_code.run / compiles / errors, cached in
videos/cpp_cache/).
"""
from vid import P, Scene, Video, show, hide, BANK
import re
import stage as st
import w_code as cx
from w_code import LET as L

PRE_LINES = cx.PRE.count("\n")


def code_of(qid):
    return re.search(r"```cpp\n(.*?)\n```", BANK[qid]["question"], re.S).group(1)


def err_lines(src):
    """source line numbers (in src) with a compile error"""
    return sorted({int(re.match(r"(\d+):", e).group(1)) - PRE_LINES for e in cx.errors(src)})


# ---------------------------------------------------------------- Q1: 24B-A-Q12
Q1 = BANK["24B-A-Q12"]
EX1 = code_of("24B-A-Q12")
assert Q1["correctId"] == "b" and [o["value"] for o in Q1["options"]][1] == "2"
EX1i = EX1.replace("void main()", "int main()")
assert cx.compiles(EX1i)
SPY1 = EX1i.replace("n = a.n;", 'n = a.n; cout << "C ";').replace("n = _n;", 'n = _n; cout << "N ";')
assert cx.run(SPY1).split() == ["N", "C", "C"]
assert not cx.compiles(EX1)                                    # clang refuses void main: only the MSVC style
E1 = EX1.split("\n")
ln1 = lambda s: next(i for i, l in enumerate(E1, 1) if s in l)
A1, A2, A3, CC1 = ln1("A a1(10);"), ln1("A a2(a1);"), ln1("A a3 = a1;"), ln1("A(const A& a)")
OPTS1 = [(o["id"], o["value"]) for o in Q1["options"]]

# ---------------------------------------------------------------- Q2: 22B-B-Q12
Q2 = BANK["22B-B-Q12"]
assert Q2["correctId"] == "c"
CLS = """class A {
public:
    A() {}
%s};
"""
PRIV_CC = "private:\n    A(const A&);\n"
PRIV_AS = "private:\n    A& operator=(const A&);\n"
COPY = "int main() {\n    A a;\n    A b = a;\n}"
ASSIGN = "int main() {\n    A a, b;\n    b = a;\n}"
for priv, copy_ok, assign_ok in ((PRIV_CC, False, True), (PRIV_AS, True, False), (PRIV_CC + PRIV_AS, False, False)):
    assert cx.compiles(CLS % priv + COPY) == copy_ok
    assert cx.compiles(CLS % priv + ASSIGN) == assign_ok
D2 = """class A {
public:
    A() {}
private:
    A(const A&);
    A& operator=(const A&);
};
int main() {
    A a, b;
    A c = a;
    b = a;
}"""
assert err_lines(D2) == [10, 11]
OPTS2 = [(o["id"], re.sub(r"`([^`]+)`", r"<code>\1</code>", o["value"])) for o in Q2["options"]]

# ---------------------------------------------------------------- Q3: 21B-A-Q19
Q3 = BANK["21B-A-Q19"]
EX3 = code_of("21B-A-Q19")
assert Q3["correctId"] == "d"
EX3i = EX3.replace("void main()", "int main()")
E3 = EX3.split("\n")
ln3 = lambda s: next(i for i, l in enumerate(E3, 1) if s in l)
N_AS, R1, R2, R3, CH, CCT, OPS = (ln3("name = that.name;"), ln3("Record r1;"), ln3("Record r2 = r1;"),
                                  ln3("Record r3;"), ln3("r3 = r2 = r1;"), ln3("Record(const Record& that)"),
                                  ln3("Record operator ="))
assert err_lines(EX3i) == [N_AS, R1, R3]                      # three lines: more than 2
# the copy lines are fine once a default constructor exists and the array line is gone
FIX3 = EX3i.replace("public:\n", "public:\n    Record() {}\n", 1).replace("        name = that.name;\n", "")
assert cx.compiles(FIX3)
OPTS3 = [(o["id"], o["value"]) for o in Q3["options"]]

# ---------------------------------------------------------------- stage pieces
code1 = cx.code("a", EX1, tags={A1: "ctor", A2: "copy", A3: "copy"}, size=23)
code2 = cx.code("b", D2, tags={5: ("פרטי", "bad"), 6: ("פרטי", "bad"), 10: ("שגיאה", "bad"), 11: ("שגיאה", "bad")},
                size=28)
code3 = cx.code("c", EX3, tags={N_AS: ("מערך = מערך", "bad"), R1: ("אין בנאי ברירת מחדל", "bad"),
                                R3: ("אין בנאי ברירת מחדל", "bad"), R2: ("תקין", "ok"), CH: ("תקין", "ok")}, size=19)

A_ = L["a"]


def stem(q, text):
    return f'<div class="qstem"><span class="qid">{q["id"]}</span>{text}</div>'


# ---------------------------------------------------------------- scenes
title = Scene("title", "", [
    P("זה מבחן הגמר של הקורס על בנאי העתקה והשמה."),
    P("נפתור שלוש שאלות אמיתיות ממבחנים, ובכל אחת נשתמש בשאלה אחת שלמדנו."),
    P("האם האובייקט נוצר עכשיו? מה פרטי ומה ציבורי? ומה הקומפיילר כותב לבד, ומה לא.", hold=0.4),
], stage='<div class="kicker">K07 · בנאי העתקה והשמה</div><h1>מבחן גמר: בנאי העתקה והשמה</h1>'
         '<p>לפתור שאלות אמיתיות מהמבחנים על בנאי העתקה והשמה.</p>', layout="title")

q1 = Scene("q1", "שאלה ראשונה", [
    P("שאלה ראשונה: כמה פעמים מופעל בנאי ההעתקה?", do=show("a")),
    P("הפונקציה הראשית כתובה כאן עם וֹויד, בסגנון של מהדר ישן. נתייחס אליה כרגילה.", do=show("a1-c")),
    P("למחלקה <code>A</code> יש בנאי שמקבל מספר, ובנאי העתקה תקין.",
      say=f"למחלקה {A_} יש בנאי שמקבל מספר, ובנאי העתקה תקין.", do=show(f"a-hl{CC1}")),
    P("השורה הראשונה בונה אובייקט ממספר עשר: בנאי רגיל.",
      do=hide(f"a-hl{CC1}") + show(f"a-hl{A1}", f"a-t{A1}")),
    P("השורה השנייה בונה אובייקט חדש מתוך <code>a1</code>: בנאי העתקה.",
      say=f"השורה השנייה בונה אובייקט חדש מתוך {A_} אחת: בנאי העתקה.",
      do=hide(f"a-hl{A1}") + show(f"a-hl{A2}", f"a-t{A2}")),
    P("והשורה השלישית? יש בה סימן שוויון, אבל זו הצהרה על אובייקט חדש. גם היא בנאי העתקה.",
      do=hide(f"a-hl{A2}", "a1-c") + show(f"a-hl{A3}", f"a-t{A3}", "a2-c")),
    P("סך הכול פעמיים. כשמוסיפים הדפסה לבנאי ההעתקה, היא אכן מודפסת פעמיים.",
      do=hide(f"a-hl{A3}") + show("q1-ok-b"), hold=0.3),
    P("שלוש סופרת גם את הבנאי הרגיל, ואחת שוכחת שסימן שוויון בהצהרה הוא אתחול.", do=show("q1-x-c", "q1-x-a")),
    P("ואין כאן שגיאת קומפילציה.", do=show("q1-x-d"), hold=0.5),
], stage=f'<div class="cx-stack">{code1}<div class="swap" style="--swap-h:90px">'
         + "<div>" + st.card("a1-c", "ex", "<code>void main</code>: סגנון של מהדר ישן, נקרא כ-<code>int main</code>") + "</div>"
         + "<div>" + st.card("a2-c", "rule", "🔑 <code>A a3 = a1;</code> הוא אתחול: בנאי העתקה") + "</div></div></div>",
   panel=stem(Q1, "כמה פעמים בתכנית הבאה מופעל בנאי ההעתקה?") + st.options("q1", OPTS1))

q2 = Scene("q2", "שאלה שנייה", [
    P("שאלה שנייה: איך גורמים לכך שאי אפשר יהיה להעתיק אף אובייקט של המחלקה?"),
    P("נזכור שיש שתי דרכים להעתיק: ליצור אובייקט חדש כעותק, או להשים לאובייקט קיים.", do=show("b1-c")),
    P("הראשונה עוברת דרך בנאי ההעתקה, והשנייה דרך אופרטור ההשמה.", hold=0.3),
    P("אם רק בנאי ההעתקה פרטי, ההשמה עדיין עובדת. ואם רק ההשמה פרטית, אפשר עדיין לבנות עותק.",
      do=show("q2-x-a", "q2-x-b")),
    P("צריך לחסום את שתיהן. הנה מחלקה שבה שתיהן פרטיות.", do=show("b", "b-hl5", "b-hl6", "b-t5", "b-t6")),
    P("השורה שבונה עותק לא מתקמפלת, וגם השורה שמשימה לא מתקמפלת. מחוץ למחלקה, אף אחת מהדרכים לא פתוחה.",
      do=hide("b-hl5", "b-hl6") + show("b-hl10", "b-hl11", "b-t10", "b-t11")),
    P("לכן התשובה: גם בנאי ההעתקה וגם אופרטור ההשמה פרטיים.", do=show("q2-ok-c", "q2-x-d"), hold=0.3),
    P("ובקוד חדש כותבים את אותו רעיון עם המילה דִילִיט אחרי החתימה, אבל ההיגיון זהה: לחסום את שתי הדרכים.",
      hold=0.5),
], stage=f'<div class="cx-stack">{code2}'
         + st.card("b1-c", "rule", "🔑 שתי דרכים להעתיק: בנאי העתקה, והשמה") + "</div>",
   panel=stem(Q2, "כיצד ניתן לגרום לכך שכל אובייקט של מחלקה <code>A</code> יהיה בלתי ניתן להעתקה?")
         + st.options("q2", OPTS2))

q3 = Scene("q3", "שאלה שלישית", [
    P("שאלה שלישית, והקשה מכולן: בכמה שורות בקטע הקוד יש שגיאות?", do=show("c")),
    P("גם כאן הפונקציה הראשית כתובה עם וֹויד. נתעלם מזה, ונחפש את השגיאות האמיתיות.", do=show("c1-c")),
    P("נתחיל במחלקה. בנאי ההעתקה ואופרטור ההשמה הם חתימות תקינות לקומפיילר.",
      do=show(f"c-hl{CCT}", f"c-hl{OPS}")),
    P("אבל בתוך ההשמה יש שורה שמשימה מערך למערך. במערכים אי אפשר לעשות השמה בסימן שוויון. שגיאה אחת.",
      do=hide(f"c-hl{CCT}", f"c-hl{OPS}") + show(f"c-hl{N_AS}", f"c-t{N_AS}")),
    P("עכשיו הפונקציה הראשית. למחלקה יש בנאי העתקה שכתבו, ואין בנאי אחר.",
      do=hide(f"c-hl{N_AS}") + show(f"c-hl{CCT}")),
    P("וכשכותבים בנאי כלשהו, גם בנאי העתקה, הקומפיילר כבר לא יוצר בנאי ברירת מחדל.", do=show("c2-c"), hold=0.3),
    P("לכן שתי השורות שמגדירות אובייקט בלי ארגומנטים הן שגיאות: עוד שתיים.",
      do=hide(f"c-hl{CCT}") + show(f"c-hl{R1}", f"c-hl{R3}", f"c-t{R1}", f"c-t{R3}")),
    P("השורה שבונה עותק, ושרשרת ההשמות, תקינות לקומפיילר.",
      do=hide(f"c-hl{R1}", f"c-hl{R3}") + show(f"c-hl{R2}", f"c-hl{CH}", f"c-t{R2}", f"c-t{CH}")),
    P("סך הכול שלוש שורות עם שגיאות, כלומר יותר משתיים.", do=hide(f"c-hl{R2}", f"c-hl{CH}") + show("q3-ok-d")),
    P("מי שעונה אחת או שתיים שוכח בדרך כלל שבנאי העתקה מבטל את בנאי ברירת המחדל.",
      do=show("q3-x-a", "q3-x-b", "q3-x-c"), hold=0.5),
], stage=f'<div class="cx-stack">{code3}</div>',
   panel=stem(Q3, "בכמה שורות בקטע הקוד הבא יש שגיאות?") + st.options("q3", OPTS3)
         + st.card("c1-c", "ex", "<code>void main</code>: סגנון של מהדר ישן, לא נספר")
         + st.card("c2-c", "trap", "⚠️ בנאי העתקה שכתבתם מבטל את בנאי ברירת המחדל"))

recap = Scene("recap", "סיכום", [
    P("לסיכום המבחן: אובייקט חדש, גם עם סימן שוויון, נבנה בבנאי העתקה.", do=show("r-1")),
    P("כדי לחסום העתקה, חוסמים את שתי הדרכים: בנאי העתקה והשמה.", do=show("r-2")),
    P("וכל בנאי שכותבים, גם בנאי העתקה, מבטל את בנאי ברירת המחדל.", do=show("r-3")),
    P("סיימתם את הקורס על בנאי העתקה והשמה. בהצלחה במבחן!", do=show("r-4"), hold=0.6),
], stage='<div class="cx-stack"><h1>בנאי העתקה והשמה</h1></div>',
   panel=st.card("r-1", "rule", "🔑 <code>A a3 = a1;</code> בנאי העתקה")
         + st.card("r-2", "rule", "🔑 בלתי ניתן להעתקה: בנאי העתקה <b>וגם</b> השמה פרטיים")
         + st.card("r-3", "trap", "⚠️ כתבתם בנאי? אין יותר בנאי ברירת מחדל אוטומטי")
         + st.card("r-4", "ex", "🏆 סיימתם את הקורס"))

VIDEO = Video("K07", "copy_control", "מבחן גמר: בנאי העתקה והשמה", [title, q1, q2, q3, recap],
              bank={"24B-A-Q12": "b", "22B-B-Q12": "c", "21B-A-Q19": "d"})
