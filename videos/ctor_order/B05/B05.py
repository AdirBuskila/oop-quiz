# -*- coding: utf-8 -*-
"""B05 · זמניים, מערכים ו-new — video script (build: tools/video/vid.py B05).

Source: courses/ctor_order/C05.js (lesson + goal). Exam anchor: 19A-A-Q7 (X x1 local in f() dies before
`cout << f()` prints the returned value; a static x4 and a global x2: `231114342`), which no guided quiz uses.
Fit: the question is about the exact moment an object dies inside an expression (the value it returned lives on),
the same idea as a temporary that dies at the semicolon while its value is kept; plus static/global at exit.
Avoided: the C05 quiz programs (T(1); between prints, const T& r = T(2), U arr[3] with a counter, new T(5) +
delete, new T(2) without delete, f(T(3)), new U[2] + delete[]), the other C0x quiz programs and the C07 boss items.
Worked examples use a new class N printing +n/-n: int s = N(4).n * 10;, an array N arr[2] = {N(1), N(2)} with a
new N(3) deleted before the end of main.
Every output is compiled and run with clang++ (w_code.run, cached in videos/cpp_cache/).
"""
from vid import P, Scene, Video, show, hide, BANK
import re
import stage as st
import w_code as cx
import w_ctor_order as co
from w_code import LET as L

CLS = """struct N {
    int n;
    N(int n) : n(n) { cout << "+" << n << " "; }
    ~N() { cout << "-" << n << " "; }
};
"""
# ---------------------------------------------------------------- example 1: a temporary, its value survives it
MAIN1 = """int main() {
    N a(1);
    int s = N(4).n * 10;
    cout << s << " ";
}"""
SRC1 = CLS + MAIN1
OUT1 = cx.run(SRC1).split()
assert OUT1 == ["+1", "+4", "-4", "40", "-1"]

# ---------------------------------------------------------------- example 2: an array and new
MAIN2 = """int main() {
    N arr[2] = { N(1), N(2) };
    N* p = new N(3);
    cout << "| ";
    delete p;
}"""
SRC2 = CLS + MAIN2
OUT2 = cx.run(SRC2).split()
assert OUT2 == ["+1", "+2", "+3", "|", "-3", "-2", "-1"]
assert cx.run(SRC2.replace("    delete p;\n", "")).split() == ["+1", "+2", "+3", "|", "-2", "-1"]   # no delete: no -3

# ---------------------------------------------------------------- exam 19A-A-Q7
Q = BANK["19A-A-Q7"]
EX = re.search(r"```cpp\n(.*?)\n```", Q["question"], re.S).group(1)
EXOUT = cx.run(EX.replace("#include <iostream>\nusing namespace std;\n", ""))
assert EXOUT == "231114342"
DIG = list(EXOUT)
OPTS = [(o["id"], co.md(o["value"])) for o in Q["options"]]
KEY = next(o["id"] for o in Q["options"] if o["value"].strip("`") == EXOUT)
assert KEY == Q["correctId"] == "a"
NONE = next(o["id"] for o in Q["options"] if "אף" in o["value"])
SHORT = next(o["id"] for o in Q["options"] if o["value"].strip("`") == "23114342")
# x1 dies before cout prints the returned value: mark the print
SPY = EX.replace("#include <iostream>\nusing namespace std;\n", "").replace("~X() { cout << n; }", "~X() { cout << \"~\" << n; }")
assert cx.run(SPY) == "231~114~3~4~2"                                    # ~1 (x1 dies) comes before the printed 1
EXL = EX.split("\n")
ln = lambda s: EXL.index(s) + 1
LX1, LRET, LX2, LX3, LCF, LX4 = (ln("    X x1(1);"), ln("    return x1.n;"), ln("X x2(2);"), ln("    X x3(3);"),
                                 ln("    cout << f();"), ln("    static X x4(4);"))
LEND = len(EXL)

# ---------------------------------------------------------------- stage pieces
OFF = CLS.count("\n")
code1 = cx.code("a", SRC1, tags={OFF + 3: ("זמני", "none")}, size=27)
out1 = cx.outstrip("ao", OUT1)
code2 = cx.code("b", SRC2, tags={OFF + 2: ("מערך", "ctor"), OFF + 3: ("new", "ctor"), OFF + 5: ("delete", "dtor")},
                size=27)
out2 = cx.outstrip("bo", OUT2)
code_ex = cx.code("e", EX, tags={LX2: ("גלובלי", "none"), LX4: ("סטטי", "none"), LCF: ("x1 נהרס לפני ההדפסה", "dtor")},
                  size=23)
out_ex = cx.outstrip("eo", DIG)

PL, MI = "פלוס", "מינוס"
X1 = f"{L['x']} אחת"


# ---------------------------------------------------------------- scenes
title = Scene("title", "", [
    P("בסרטון הזה נכיר אובייקטים שלא נוצרים כמו משתנה רגיל: אובייקט זמני, מערך, ואובייקט שנוצר עם ניו.",
      say="בסרטון הזה נכיר אובייקטים שלא נוצרים כמו משתנה רגיל: אובייקט זמני, מערך, ואובייקט שנוצר עם נְיוּ."),
    P("לכל אחד מהם נשאל את אותה שאלה: מתי הוא נבנה, ומתי בדיוק הוא נהרס."),
    P("ובסוף נפתור שאלה אמיתית ממבחן.", hold=0.4),
], stage='<div class="kicker">B05 · סדר בנייה והריסה</div><h1>זמניים, מערכים ו-new</h1>'
         '<p>לדעת מתי נהרס אובייקט זמני, באיזה סדר נבנה ונהרס מערך, ומה עושים new ו-delete.</p>', layout="title")

idea = Scene("idea", "הרעיון", [
    P("אובייקט זמני הוא אובייקט בלי שם, שנוצר באמצע ביטוי. הוא נהרס בסוף הביטוי כולו, בנקודה-פסיק.",
      do=show("i-1")),
    P("ויש חריג אחד: הפניה קבועה שמאותחלת מאובייקט זמני מאריכה את חייו עד סוף הבלוק.", do=show("i-2")),
    P("איברי מערך נבנים לפי האינדקס, מאפס והלאה, ונהרסים בסדר ההפוך.", do=show("i-3")),
    P("ואובייקט שנוצר עם ניו חי עד שקוראים לדיליט. בלי דיליט, ההורס שלו לא ירוץ בכלל.",
      say="ואובייקט שנוצר עם נְיוּ חי עד שקוראים לדִּילִיט. בלי דִּילִיט, ההורס שלו לא ירוץ בכלל.",
      do=show("i-4")),
    P("ומערך שנוצר עם ניו משוחרר בדיליט עם סוגריים מרובעים.",
      say="ומערך שנוצר עם נְיוּ משוחרר בדִּילִיט עם סוגריים מרובעים.", do=show("i-5"), hold=0.4),
], stage=st.card("i-1", "rule", "🔑 <b>זמני:</b> עד סוף הביטוי, הנקודה-פסיק")
         + st.card("i-2", "ex", "<code>const N&amp; r = N(7);</code> חי עד סוף הבלוק")
         + st.card("i-3", "rule", "🔑 <b>מערך:</b> נבנה מאינדקס 0, נהרס מהאחרון"),
   panel=st.card("i-4", "rule", "🔑 <b><code>new</code>:</b> חי עד <code>delete</code>")
         + st.card("i-5", "ex", "<code>new N[k]</code> משוחרר ב-<code>delete[]</code>"))

ex1 = Scene("ex1", "אובייקט זמני", [
    P("המחלקה <code>N</code> מדפיסה פלוס ומספר בבנייה, ומינוס ומספר בהריסה.",
      say=f"המחלקה {L['n']} מדפיסה פלוס ומספר בבנייה, ומינוס ומספר בהריסה.", do=show("a", "ao")),
    P("<code>N a(1);</code> משתנה מקומי רגיל: פלוס אחת.", say=f"השורה {L['n']} {L['a']} של אחת: משתנה מקומי רגיל. פלוס אחת.",
      do=show(f"a-hl{OFF + 2}", "ao-o0")),
    P("בשורה הבאה <code>N(4)</code> הוא אובייקט זמני. הוא נבנה, ומודפס פלוס ארבע.",
      say=f"בשורה הבאה, {L['n']} של ארבע הוא אובייקט זמני. הוא נבנה, ומודפס פלוס ארבע.",
      do=hide(f"a-hl{OFF + 2}") + show(f"a-hl{OFF + 3}", f"a-t{OFF + 3}", "ao-o1")),
    P("לוקחים ממנו את השדה, כופלים בעשר, ושומרים ארבעים במשתנה <code>s</code>.",
      say=f"לוקחים ממנו את השדה, כופלים בעשר, ושומרים ארבעים במשתנה {L['s']}."),
    P("בנקודה-פסיק הביטוי נגמר, והזמני נהרס מיד: מינוס ארבע.", do=show("ao-o2")),
    P("אבל הערך ארבעים כבר הועתק, ולכן ההדפסה בשורה הבאה עדיין מדפיסה ארבעים.",
      do=hide(f"a-hl{OFF + 3}") + show(f"a-hl{OFF + 4}", "ao-o3")),
    P("ובסוף הבלוק נהרס המקומי: מינוס אחת.", do=hide(f"a-hl{OFF + 4}") + show(f"a-hl{OFF + 5}", "ao-o4", "a1-c")),
    P("האובייקט מת, אבל הערך שלקחנו ממנו ממשיך לחיות. נזכור את זה לשאלת המבחן.", hold=0.4),
], stage=f'<div class="cx-stack">{code1}{out1}</div>',
   panel=st.card("a1-c", "rule", "🔑 זמני נהרס בנקודה-פסיק, אבל ערך שהועתק ממנו נשאר"))

ex2 = Scene("ex2", "מערך ו-new", [
    P("עכשיו מערך של שני אובייקטים, ואחריו אובייקט שנוצר עם ניו.",
      say="עכשיו מערך של שני אובייקטים, ואחריו אובייקט שנוצר עם נְיוּ.", do=show("b", "bo")),
    P("איברי המערך נבנים לפי האינדקס: פלוס אחת, ואז פלוס שתיים.",
      do=show(f"b-hl{OFF + 2}", f"b-t{OFF + 2}", "bo-o0", "bo-o1")),
    P("ניו בונה את האובייקט מיד: פלוס שלוש. המצביע <code>p</code> רק זוכר איפה הוא.",
      say=f"נְיוּ בונה את האובייקט מיד: פלוס שלוש. המצביע {L['p']} רק זוכר איפה הוא.",
      do=hide(f"b-hl{OFF + 2}") + show(f"b-hl{OFF + 3}", f"b-t{OFF + 3}", "bo-o2")),
    P("אחרי הקו האנכי, דיליט מפעיל את ההורס: מינוס שלוש.", say="אחרי הקו האנכי, דִּילִיט מפעיל את ההורס: מינוס שלוש.",
      do=hide(f"b-hl{OFF + 3}") + show("bo-o3", f"b-hl{OFF + 5}", f"b-t{OFF + 5}", "bo-o4")),
    P("ובסוף הבלוק נהרס המערך, מהאיבר האחרון לראשון: מינוס שתיים, ואז מינוס אחת.",
      do=hide(f"b-hl{OFF + 5}") + show(f"b-hl{OFF + 6}", "bo-o5", "bo-o6")),
    P("ואם נמחק את שורת הדיליט? אז מינוס שלוש לא יודפס בכלל. לא בסוף הבלוק, ולא בסוף התכנית.",
      say="ואם נמחק את שורת הדִּילִיט? אז מינוס שלוש לא יודפס בכלל. לא בסוף הבלוק, ולא בסוף התכנית.",
      do=hide(f"b-hl{OFF + 6}") + show("b1-c")),
    P("המצביע עצמו הוא משתנה מקומי, ולכן הוא נעלם. אבל הוא לא הורס את מה שהוא מצביע עליו.", hold=0.4),
], stage=f'<div class="cx-stack">{code2}{out2}</div>',
   panel=st.card("b1-c", "trap", "⚠️ בלי <code>delete</code> ההורס לא רץ, אף פעם"))

exam = Scene("exam", "שאלה ממבחן", [
    P("שאלה ממבחן: מה מדפיסה התכנית?", do=show("e")),
    P("כאן הבנאי מדפיס את המספר, וגם ההורס מדפיס אותו. כל מספר יופיע פעמיים."),
    P("לפני הפונקציה הראשית נבנה הגלובלי <code>x2</code>: שתיים.",
      say=f"לפני הפונקציה הראשית נבנה הגלובלי {L['x']} שתיים: מודפס שתיים.",
      do=show(f"e-hl{LX2}", f"e-t{LX2}", "eo", "eo-o0")),
    P("בפונקציה הראשית נבנה <code>x3</code>: שלוש.", say=f"בפונקציה הראשית נבנה {L['x']} שלוש: מודפס שלוש.",
      do=hide(f"e-hl{LX2}") + show(f"e-hl{LX3}", "eo-o1")),
    P("עכשיו השורה המעניינת. כדי להדפיס את מה ש-<code>f</code> מחזירה, קודם צריך לקרוא לה.",
      say=f"עכשיו השורה המעניינת. כדי להדפיס את מה ש{L['f']} מחזירה, קודם צריך לקרוא לה.",
      do=hide(f"e-hl{LX3}") + show(f"e-hl{LCF}")),
    P("בתוך <code>f</code> נבנה <code>x1</code>: אחת. הפונקציה מחזירה עותק של השדה שלו.",
      say=f"בתוך {L['f']} נבנה {X1}: מודפס אחת. הפונקציה מחזירה עותק של השדה שלו.",
      do=show(f"e-hl{LX1}", f"e-hl{LRET}", "eo-o2")),
    P("כשהפונקציה חוזרת, <code>x1</code> נהרס: עוד אחת. ורק אז מודפס הערך המוחזר: אחת בפעם השלישית.",
      say=f"כשהפונקציה חוזרת, {X1} נהרס: עוד אחת. ורק אז מודפס הערך המוחזר: אחת בפעם השלישית.",
      do=hide(f"e-hl{LX1}", f"e-hl{LRET}") + show(f"e-t{LCF}", "eo-o3", "eo-o4")),
    P("בדיוק כמו בדוגמה עם הזמני: האובייקט כבר מת, אבל הערך שלו הועתק ושרד.", do=show("e1-c")),
    P("אחר כך נבנה הסטטי <code>x4</code>: ארבע.", say=f"אחר כך נבנה הסטטי {L['x']} ארבע: מודפס ארבע.",
      do=hide(f"e-hl{LCF}") + show(f"e-hl{LX4}", f"e-t{LX4}", "eo-o5")),
    P("בסוף הפונקציה הראשית נהרס המקומי <code>x3</code>: שלוש. ואחריו הסטטי והגלובלי, הפוך לבנייתם: ארבע, ואז שתיים.",
      say=f"בסוף הפונקציה הראשית נהרס המקומי {L['x']} שלוש. ואחריו הסטטי והגלובלי, הפוך לבנייתם: ארבע, ואז שתיים.",
      do=hide(f"e-hl{LX4}") + show(f"e-hl{LEND}", "eo-o6", "eo-o7", "eo-o8")),
    P("תשע ספרות: שתיים, שלוש, שלוש פעמים אחת, ארבע, שלוש, ארבע, שתיים. זו התשובה הנכונה.", do=show(f"q-ok-{KEY}")),
    P("התשובה הקצרה יותר מאבדת את אחת האחדות: או את ההריסה של <code>x1</code>, או את הערך המוחזר.",
      say=f"התשובה הקצרה יותר מאבדת את אחת האחדות: או את ההריסה של {X1}, או את הערך המוחזר.",
      do=show(*[f"q-x-{o}" for o, _ in OPTS if o not in (KEY, NONE)])),
    P("וכיוון שאחת התשובות נכונה, גם האפשרות שאף תשובה אינה נכונה נפסלת.", do=show(f"q-x-{NONE}"), hold=0.5),
], stage=f'<div class="cx-stack">{code_ex}</div>',
   panel=f'<div class="qstem"><span class="qid">{Q["id"]}</span>מה מדפיסה התכנית?</div>'
         + st.options("q", OPTS) + out_ex
         + st.card("e1-c", "rule", "🔑 <code>x1</code> נהרס, הערך שלו שורד"))

recap = Scene("recap", "סיכום", [
    P("לסיכום: אובייקט זמני נהרס בסוף הביטוי, בנקודה-פסיק. ערך שהועתק ממנו ממשיך לחיות.", do=show("r-1")),
    P("איברי מערך נבנים לפי האינדקס, ונהרסים מהאחרון לראשון.", do=show("r-2")),
    P("אובייקט של ניו נהרס רק בדיליט. בלי דיליט, ההורס שלו לא ירוץ אף פעם.",
      say="אובייקט של נְיוּ נהרס רק בדִּילִיט. בלי דִּילִיט, ההורס שלו לא ירוץ אף פעם.", do=show("r-3")),
    P("ומקומי של פונקציה נהרס כשהיא חוזרת, לפני שמישהו משתמש בערך שהחזירה. נתראה ברמה הבאה.",
      do=show("r-4"), hold=0.6),
], stage=f'<div class="cx-stack">{cx.code("rc", SRC2, size=27)}</div>',
   panel=st.card("r-1", "rule", "🔑 זמני: עד הנקודה-פסיק")
         + st.card("r-2", "rule", "🔑 מערך: בונים 0..n-1, הורסים מהסוף")
         + st.card("r-3", "trap", "⚠️ <code>new</code> בלי <code>delete</code>: אין הורס")
         + st.card("r-4", "rule", "🔑 מקומי של פונקציה: נהרס בחזרה ממנה"))

VIDEO = Video("B05", "ctor_order", "זמניים, מערכים ו-new", [title, idea, ex1, ex2, exam, recap],
              bank={"19A-A-Q7": KEY})
