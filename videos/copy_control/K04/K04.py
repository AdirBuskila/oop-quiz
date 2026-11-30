# -*- coding: utf-8 -*-
"""K04 · העתקה רדודה ומצביעים — video script (build: tools/video/vid.py K04).

Source: courses/copy_control/C04.js (lesson + goal). Exam anchor: 19A-A-Q19 (class X with new in the constructor and
delete in the destructor, `x2 = x1;`: the error happens in the destructor), which no guided quiz uses.
Avoided on purpose: the five C04 quiz programs (S a(5) / b = a / *b.p = 9 with a.p == b.p; a = b then *b.p = 7; the
int arr[3] field; the vector field; the P with int n + int* p printing 15), the C05 programs, and the boss items.
Arrays and vector fields are not shown (their quiz answers would follow directly). The worked examples use a new
class Cell: the pointer is copied but the block is shared, then `b.v = new int(10)` shows that the pointer itself is
the copy's own; and a by-value parameter that changes the caller's block. The double delete of the exam is shown
with a logging destructor (it records each freed address instead of deleting), never by running the crash.
Every output below is compiled and run with clang++ (w_code.run, cached in videos/cpp_cache/).
"""
from vid import P, Scene, Video, show, hide, BANK
import re
import stage as st
import w_code as cx
from w_code import LET as L

# ---------------------------------------------------------------- programs (verified)
CELL = """struct Cell {
    int* v;
    Cell(int x) : v(new int(x)) {}
};
"""
MAIN1 = """int main() {
    Cell a(3);
    Cell b = a;
    *b.v += 1;
    cout << *a.v << " ";
    b.v = new int(10);
    *b.v += 1;
    cout << *a.v << " " << *b.v;
}"""
SRC1 = CELL + MAIN1
OUT1 = cx.run(SRC1).split()
assert OUT1 == ["4", "4", "11"]
# after Cell b = a; both hold the same address
assert cx.run(CELL + "int main() {\n    Cell a(3);\n    Cell b = a;\n    cout << (a.v == b.v);\n}") == "1"
# after b.v = new int(10); they don't
assert cx.run(CELL + "int main() {\n    Cell a(3);\n    Cell b = a;\n    b.v = new int(10);\n    cout << (a.v == b.v);\n}") == "0"

FUN2 = """void bump(Cell c)  { *c.v += 5; }
void reset(Cell c) { c.v = nullptr; }
int main() {
    Cell a(1);
    bump(a);
    reset(a);
    cout << *a.v;
}"""
SRC2 = CELL + FUN2
assert cx.run(SRC2) == "6"
assert cx.run(CELL + FUN2.replace("    reset(a);\n", "")) == "6"            # bump alone: 1 + 5
assert cx.run(CELL + FUN2.replace("    bump(a);\n", "")) == "1"             # reset alone changes nothing in a

# exam 19A-A-Q19
Q = BANK["19A-A-Q19"]
EX = re.search(r"```cpp\n(.*?)\n```", Q["question"], re.S).group(1)
assert Q["correctId"] == "b"
assert cx.compiles(EX)
DTOR = "~X() { delete p; }"
assert DTOR in EX
# the same program with a destructor that logs each address it frees (and does not really free it)
SPY = EX.replace("class X {", "int* freed[4]; int nf = 0;\nclass X {").replace(
    DTOR, '~X() { bool again = false; for (int i = 0; i < nf; i++) if (freed[i] == p) again = true;\n'
          '           freed[nf++] = p; cout << (again ? "again" : "free") << *p << " "; }')
assert cx.run(SPY).split() == ["free1", "again1"]        # x2 dies first and frees block 1; x1 frees block 1 again
# and the block that held 2 is never freed (leaked by x2 = x1)
assert "2" not in cx.run(SPY)
# without x2 = x1 every block is freed once
assert cx.run(SPY.replace("    x2 = x1;\n", "")).split() == ["free2", "free1"]
OPTS = [(o["id"], o["value"]) for o in Q["options"]]
EXL = EX.split("\n")
ln = lambda s: next(i for i, l in enumerate(EXL, 1) if s in l)
L_CT, L_DT, L_X1, L_X2, L_AS, L_END = ln("X(int i = 0)"), ln("~X()"), ln("X x1(1);"), ln("X x2(2);"), ln("x2 = x1;"), \
    len(EXL)

# ---------------------------------------------------------------- stage pieces
code1 = cx.code("a", SRC1, tags={7: ("אותה כתובת", "copy"), 8: ("הבלוק המשותף", "assign"),
                                 10: ("כתובת חדשה", "ok")}, size=28)
out1 = cx.outstrip("ao", OUT1)
code2 = cx.code("b", SRC2, tags={5: ("משנה את הבלוק", "assign"), 6: ("משנה רק את העותק", "none")}, size=28)
out2 = cx.outstrip("bo", ["6"])
code_ex = cx.code("e", EX, tags={L_AS: ("השמה רדודה", "assign"), L_DT: ("delete פעמיים", "bad")}, size=24)


def mem(id_, rows):
    """a small memory picture as a card: rows of (object, block text)"""
    body = "<br>".join(f"<code>{o}</code> ⟵ {b}" for o, b in rows)
    return st.card(id_, "ex", body)


# ---------------------------------------------------------------- scenes
title = Scene("title", "", [
    P("בסרטון הזה נראה מה קורה כשמעתיקים אובייקט שיש בו מצביע, ולא כתבנו בנאי העתקה."),
    P("נבין מה משותף לשני העותקים, ומה שייך לכל אחד מהם."),
    P("ובסוף נפתור שאלה ממבחן, ונגלה איפה בדיוק התכנית נופלת.", hold=0.4),
], stage='<div class="kicker">K04 · בנאי העתקה והשמה</div><h1>העתקה רדודה ומצביעים</h1>'
         '<p>לצפות מה משותף ומה עצמאי אחרי העתקת ברירת המחדל.</p>', layout="title")

idea = Scene("idea", "הרעיון", [
    P("כשלא כותבים בנאי העתקה או השמה, הקומפיילר מעתיק את האובייקט שדה אחרי שדה."),
    P("שדה של מספר מועתק כערך. כל עותק מקבל מספר משלו.", do=show("i-1")),
    P("אבל מה הערך של מצביע? כתובת. ולכן ההעתקה מעתיקה את הכתובת, ולא את מה שנמצא בה.", do=show("i-2")),
    P("שני האובייקטים מצביעים עכשיו לאותו בלוק בזיכרון. זו העתקה רדודה.", do=show("i-r1"), hold=0.3),
    P("ומה שהוקצה בבלוק לא שייך לאף אחד מהם לבד: שינוי דרך אחד נראה גם דרך השני.", do=show("i-r2"), hold=0.4),
], stage='<div class="cx-stack">' + st.card("i-1", "ex", "<code>int n</code>: הערך מועתק, כל עותק עצמאי")
         + st.card("i-2", "ex", "<code>int* p</code>: <b>הכתובת</b> מועתקת, הבלוק עצמו לא") + '</div>',
   panel=st.card("i-r1", "rule", "🔑 העתקה רדודה של מצביע = שני אובייקטים, בלוק אחד")
         + st.card("i-r2", "trap", "⚠️ שינוי דרך עותק אחד נראה גם בשני"))

ex1 = Scene("ex1", "בלוק משותף", [
    P("המחלקה <code>Cell</code> מחזיקה מצביע <code>v</code> לבלוק שהוקצה בבנאי. אין לה בנאי העתקה משלה.",
      say=f"המחלקה סֶל מחזיקה מצביע בשם {L['v']} לבלוק שהוקצה בבנאי. אין לה בנאי העתקה משלה.",
      do=show("a", "ao")),
    P("<code>Cell a(3);</code> מקצה בלוק עם שלוש.", say=f"סֶל {L['a']}, ובסוגריים שלוש, מקצה בלוק עם שלוש.",
      do=show("a-hl6", "m1")),
    P("<code>Cell b = a;</code> מעתיקה את השדה <code>v</code>, כלומר את הכתובת. שני המצביעים מצביעים לאותו בלוק.",
      say=f"סֶל {L['b']} שווה {L['a']} מעתיקה את השדה {L['v']}, כלומר את הכתובת. שני המצביעים מצביעים לאותו בלוק.",
      do=hide("a-hl6", "m1") + show("a-hl7", "a-t7", "m2")),
    P("עכשיו מוסיפים אחת דרך <code>b</code>. הבלוק המשותף הופך לארבע.",
      say=f"עכשיו מוסיפים אחת דרך {L['b']}. הבלוק המשותף הופך לארבע.",
      do=hide("a-hl7", "m2") + show("a-hl8", "a-t8", "m3")),
    P("ולכן ההדפסה דרך <code>a</code> נותנת ארבע, למרות שלא נגענו ב-<code>a</code>.",
      say=f"ולכן ההדפסה דרך {L['a']} נותנת ארבע, למרות שלא נגענו ב{L['a']}.",
      do=hide("a-hl8") + show("a-hl9", "ao-o0"), hold=0.3),
    P("אבל המצביע עצמו כן שייך לכל עותק. השורה הבאה מכוונת את <code>b.v</code> לבלוק חדש, עם עשר.",
      say=f"אבל המצביע עצמו כן שייך לכל עותק. השורה הבאה מכוונת את המצביע של {L['b']} לבלוק חדש, עם עשר.",
      do=hide("a-hl9", "m3") + show("a-hl10", "a-t10", "m4")),
    P("מכאן הם נפרדו. ההוספה דרך <code>b</code> משנה רק את הבלוק החדש, לאחת עשרה.",
      say=f"מכאן הם נפרדו. ההוספה דרך {L['b']} משנה רק את הבלוק החדש, לאחת עשרה.",
      do=hide("a-hl10") + show("a-hl11")),
    P("וההדפסה האחרונה: ארבע דרך <code>a</code>, ואחת עשרה דרך <code>b</code>.",
      say=f"וההדפסה האחרונה: ארבע דרך {L['a']}, ואחת עשרה דרך {L['b']}.",
      do=hide("a-hl11") + show("a-hl12", "ao-o1", "ao-o2"), hold=0.3),
    P("כלומר: המצביעים הם שני משתנים נפרדים. רק הבלוק שהם מצביעים אליו משותף, כל עוד הם מצביעים לאותו מקום.",
      do=hide("a-hl12") + show("a1-c"), hold=0.4),
], stage=f'<div class="cx-stack">{code1}{out1}</div>',
   panel=mem("m1", [("a.v", "בלוק: 3")]) + mem("m2", [("a.v", "בלוק: 3"), ("b.v", "אותו בלוק")])
         + mem("m3", [("a.v", "בלוק: 4"), ("b.v", "אותו בלוק")])
         + mem("m4", [("a.v", "בלוק: 4"), ("b.v", "בלוק חדש: 10")])
         + st.card("a1-c", "rule", "🔑 המצביע מועתק כערך; הבלוק שהוא מצביע אליו משותף"))

ex2 = Scene("ex2", "פרמטר לפי ערך", [
    P("ומה קורה בפרמטר לפי ערך? גם הוא נבנה בהעתקה הרדודה של ברירת המחדל.", do=show("b", "b-hl1")),
    P("<code>bump</code> מקבלת עותק <code>c</code>, ומוסיפה חמש דרך המצביע שלו.",
      say=f"בָּאמְפּ מקבלת עותק בשם {L['c']}, ומוסיפה חמש דרך המצביע שלו.",
      do=hide("b-hl1") + show("b-hl5", "b-t5")),
    P("המצביע של העותק מצביע לבלוק של <code>a</code>. אז הבלוק של <code>a</code> עולה מאחת לשש.",
      say=f"המצביע של העותק מצביע לבלוק של {L['a']}. אז הבלוק של {L['a']} עולה מאחת לשש."),
    P("<code>reset</code> לעומת זאת משנה את המצביע של העותק עצמו, לא את הבלוק.",
      say="רִיסֶט לעומת זאת משנה את המצביע של העותק עצמו, לא את הבלוק.",
      do=hide("b-hl5") + show("b-hl6", "b-t6")),
    P("העותק נעלם בסוף הפונקציה, ו-<code>a</code> לא מרגיש בכלום.",
      say=f"העותק נעלם בסוף הפונקציה, ו{L['a']} לא מרגיש בכלום."),
    P("לכן מודפס שש.", do=hide("b-hl6") + show("b-hl8", "bo-o0"), hold=0.3),
    P("פרמטר לפי ערך הוא עותק, אבל עם מצביע רדוד הוא עדיין יכול לשנות את הבלוק של מי שקרא לו.",
      do=hide("b-hl8") + show("b1-c"), hold=0.4),
], stage=f'<div class="cx-stack">{code2}{out2}</div>',
   panel=st.card("b1-c", "trap", "⚠️ גם פרמטר לפי ערך משתף את הבלוק"))

exam = Scene("exam", "שאלה ממבחן", [
    P("שאלה ממבחן: איפה מתקבלת שגיאה בקטע הקוד הזה?", do=show("e")),
    P("המחלקה <code>X</code> מקצה בלוק בבנאי, ומשחררת אותו בהורס. אבל אין לה השמה משלה.",
      say=f"המחלקה {L['x']} מקצה בלוק בבנאי, ומשחררת אותו בהורס. אבל אין לה השמה משלה.",
      do=show(f"e-hl{L_CT}", f"e-hl{L_DT}")),
    P("שני אובייקטים: <code>x1</code> עם בלוק של אחת, ו-<code>x2</code> עם בלוק של שתיים.",
      say=f"שני אובייקטים: {L['x']} אחת עם בלוק של אחת, ו{L['x']} שתיים עם בלוק של שתיים.",
      do=hide(f"e-hl{L_CT}", f"e-hl{L_DT}") + show(f"e-hl{L_X1}", f"e-hl{L_X2}", "n1")),
    P("ההשמה <code>x2 = x1</code> היא השמת ברירת המחדל, והיא מעתיקה רק את הכתובת.",
      say=f"ההשמה {L['x']} שתיים שווה {L['x']} אחת היא השמת ברירת המחדל, והיא מעתיקה רק את הכתובת.",
      do=hide(f"e-hl{L_X1}", f"e-hl{L_X2}", "n1") + show(f"e-hl{L_AS}", f"e-t{L_AS}", "n2")),
    P("עכשיו שניהם מצביעים לבלוק של אחת, והבלוק של שתיים אבד.", hold=0.3),
    P("עד כאן אין שגיאה: הבנאים רצו, וההשמה רק העתיקה כתובת.", do=show("q-x-a", "q-x-c")),
    P("הבעיה מתחילה בסוף הפונקציה הראשית, כשההורסים רצים, בסדר הפוך לבנייה.",
      do=hide(f"e-hl{L_AS}") + show(f"e-hl{L_END}")),
    P("קודם נהרס <code>x2</code>, ומשחרר את הבלוק של אחת.",
      say=f"קודם נהרס {L['x']} שתיים, ומשחרר את הבלוק של אחת.", do=hide("n2") + show("n3")),
    P("ואז נהרס <code>x1</code>, ומנסה לשחרר את אותו בלוק שוב. זו שגיאה בזמן ריצה, בתוך ההורס.",
      say=f"ואז נהרס {L['x']} אחת, ומנסה לשחרר את אותו בלוק שוב. זו שגיאה בזמן ריצה, בתוך ההורס.",
      do=hide(f"e-hl{L_END}", "n3") + show(f"e-hl{L_DT}", f"e-t{L_DT}", "n4", "q-ok-b")),
    P("לכן גם התשובה שאין שגיאה נפסלת.", do=show("q-x-d"), hold=0.3),
    P("השמה רדודה גרמה לשני דברים: בלוק שאבד, ובלוק ששוחרר פעמיים.", hold=0.5),
], stage=f'<div class="cx-row">{code_ex}<div class="swap" style="--swap-h:260px;width:420px">'
         + "".join(f"<div>{m}</div>" for m in (
             mem("n1", [("x1.p", "בלוק: 1"), ("x2.p", "בלוק: 2")]),
             mem("n2", [("x1.p", "בלוק: 1"), ("x2.p", "אותו בלוק (הבלוק של 2 אבד)")]),
             mem("n3", [("~x2", "משחרר את הבלוק של 1")]),
             mem("n4", [("~x1", "משחרר את אותו בלוק שוב ✗")])))
         + '</div></div>',
   panel=f'<div class="qstem"><span class="qid">{Q["id"]}</span>בקטע הקוד הבא:</div>'
         + st.options("q", OPTS))

recap = Scene("recap", "סיכום", [
    P("לסיכום: העתקת ברירת המחדל מעתיקה שדה אחרי שדה.", do=show("r-1")),
    P("מצביע מועתק ככתובת, ולכן שני העותקים חולקים את אותו בלוק, וכל שינוי בבלוק נראה בשניהם.", do=show("r-2")),
    P("גם השמה רדודה וגם פרמטר לפי ערך משתפים את הבלוק.", do=show("r-3")),
    P("וכשיש הורס שמשחרר את הבלוק, הוא ישוחרר פעמיים. איך מתקנים את זה? ברמה הבאה.", do=show("r-4"), hold=0.6),
], stage='<div class="cx-stack"><h1>העתקה רדודה</h1></div>',
   panel=st.card("r-1", "rule", "🔑 ברירת המחדל: שדה אחרי שדה")
         + st.card("r-2", "rule", "🔑 מצביע: הכתובת מועתקת, הבלוק משותף")
         + st.card("r-3", "ex", "השמת ברירת מחדל ופרמטר לפי ערך: אותו שיתוף")
         + st.card("r-4", "trap", "⚠️ הורס עם <code>delete</code> + העתקה רדודה = שחרור כפול"))

VIDEO = Video("K04", "copy_control", "העתקה רדודה ומצביעים", [title, idea, ex1, ex2, exam, recap],
              bank={"19A-A-Q19": "b"})
