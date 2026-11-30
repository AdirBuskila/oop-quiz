# -*- coding: utf-8 -*-
"""K01 · בנאי העתקה או השמה? — video script (build: tools/video/vid.py K01).

Source: courses/copy_control/C01.js (lesson + goal). Exam anchor: 25B-A-Q14 (an empty class, three copy lines: how
many lines have errors? 0, the compiler writes the copy constructor and the assignment), which no guided quiz uses.
Avoided on purpose: the five C01 quiz programs (struct T printing D/C/A, the K::n counter, the class with only
operator=) and the C07 boss items (19A-A-Q9, 19A-A-Q21, 23S-A-Q2, 23B-B-Q9, 25B-A-Q11); 24B-A-Q12 is left for a
later video. Worked examples use a new class S that prints N / C / A, and a function taking S by value.
Every output below is compiled and run with clang++ (w_code.run, cached in videos/cpp_cache/ for the cloud runners).
"""
from vid import P, Scene, Video, show, hide, BANK
import re
import stage as st
import w_code as cx
from w_code import LET as L

# ---------------------------------------------------------------- programs (verified)
S_CLASS = """struct S {
    S()                    { cout << "N "; }
    S(const S&)            { cout << "C "; }
    S& operator=(const S&) { cout << "A "; return *this; }
};
"""
MAIN1 = """int main() {
    S x;
    S y(x);
    S z = y;
    y = z;
    S v;
    v = x;
}"""
SRC1 = S_CLASS + MAIN1
OUT1 = cx.run(SRC1).split()
assert OUT1 == ["N", "C", "C", "A", "N", "A"]
# one line at a time: what each statement of main adds to the output
BODY1 = MAIN1.split("\n")[1:-1]
STEP1 = []
for k in range(1, len(BODY1) + 1):
    STEP1.append(cx.run(S_CLASS + "int main() {\n" + "\n".join(BODY1[:k]) + "\n    cout << \"| \";\n" + "}").split())
assert [s[:-1] for s in STEP1] == [OUT1[:k] for k in range(1, 7)]       # each line adds exactly one letter

# idea: the three lines of the rule, after `S a;`
IDEA = "S b = a;\nS c(a);\nc = b;"
assert cx.run(S_CLASS + "int main() {\n S a;\n" + IDEA + "\n}").split() == ["N", "C", "C", "A"]

# trap scene: '=' in a declaration vs an assignment, and a by-value parameter
FUN2 = """void show(S s) { cout << "| "; }
int main() {
    S x;
    S y = x;
    y = x;
    show(y);
}"""
OUT2 = cx.run(S_CLASS + FUN2).split()
assert OUT2 == ["N", "C", "A", "C", "|"]
assert cx.run(S_CLASS + FUN2.replace("void show(S s)", "void show(const S& s)")).split() == ["N", "C", "A", "|"]

# exam 25B-A-Q14
Q = BANK["25B-A-Q14"]
EX = re.search(r"```cpp\n(.*?)\n```", Q["question"], re.S).group(1)
assert Q["correctId"] == "a" and [o["value"] for o in Q["options"]][0] == "0"
assert cx.compiles(EX) and cx.run(EX) == ""                              # 0 errors: it compiles and runs
# the implicit members really are called: give A a member that reports its own copies
SPY = ("struct M { M() {} M(const M&) { cout << \"C \"; } M& operator=(const M&) { cout << \"A \"; return *this; } };\n"
       + EX.replace("class A {};", "class A { M m; };"))
assert cx.run(SPY).split() == ["C", "C", "A"]                           # A b = a; A c(b); a = b;
# the trap claim: without the compiler's versions, the copy lines would fail
assert not cx.compiles(EX.replace("class A {};", "class A { public: A() {} A(const A&) = delete; };"))
OPTS = [(o["id"], o["value"]) for o in Q["options"]]

# ---------------------------------------------------------------- stage pieces
code_idea = cx.code("i", IDEA, tags={1: "copy", 2: "copy", 3: "assign"}, numbers=False, size=40)
code1 = cx.code("a", SRC1, tags={7: "ctor", 8: "copy", 9: "copy", 10: "assign", 11: "ctor", 12: "assign"}, size=27)
out1 = cx.outstrip("ao", OUT1)
code2 = cx.code("b", FUN2, tags={3: "ctor", 4: "copy", 5: "assign", 6: ("בנאי העתקה לפרמטר", "copy")}, size=30)
out2 = cx.outstrip("bo", OUT2)
code_ex = cx.code("e", EX, tags={4: "ctor", 5: "copy", 6: "copy", 7: "assign"}, size=32)

N, C, A = "אֶן", "סִי", "אֵיי"


def step(pfx, line, k, prev=None):
    """show line `line`'s highlight + tag and output token k; hide the previous highlight"""
    return (hide(f"{pfx}-hl{prev}") if prev else []) + show(f"{pfx}-hl{line}", f"{pfx}-t{line}", f"{pfx}o-o{k}")


# ---------------------------------------------------------------- scenes
title = Scene("title", "", [
    P("בסרטון הזה נלמד להבחין בין בנאי העתקה לבין אופרטור השמה."),
    P("נעבור על תכנית שורה אחרי שורה, ונראה מה כל שורה מדפיסה."),
    P("ובסוף נפתור שאלה אמיתית ממבחן.", hold=0.4),
], stage='<div class="kicker">K01 · בנאי העתקה והשמה</div><h1>בנאי העתקה או השמה?</h1>'
         '<p>להבחין בכל שורה אם נקרא בנאי העתקה או אופרטור השמה.</p>', layout="title")

idea = Scene("idea", "הרעיון", [
    P("יש שלוש צורות שורה שמעתיקות אובייקט, וכדי לדעת מה נקרא בכל אחת, שואלים שאלה אחת.", do=show("i")),
    P("האם האובייקט שבצד שמאל כבר קיים, או שהוא נוצר עכשיו, בשורה הזאת?", do=show("i-q")),
    P("<code>S b = a;</code> יוצרת אובייקט חדש בשם <code>b</code>, ולכן נקרא **בנאי העתקה**.",
      say=f"השורה אֶס {L['b']} שווה {L['a']} יוצרת אובייקט חדש בשם {L['b']}, ולכן נקרא בנאי העתקה.",
      do=show("i-hl1", "i-t1")),
    P("<code>S c(a);</code> גם יוצרת אובייקט חדש: שוב בנאי העתקה.",
      say=f"השורה אֶס {L['c']}, ובסוגריים {L['a']}, גם יוצרת אובייקט חדש: שוב בנאי העתקה.",
      do=hide("i-hl1") + show("i-hl2", "i-t2")),
    P("אבל <code>c = b;</code> לא יוצרת כלום. שני האובייקטים כבר קיימים, ולכן נקרא **אופרטור השמה**.",
      say=f"אבל השורה {L['c']} שווה {L['b']} לא יוצרת כלום. שני האובייקטים כבר קיימים, ולכן נקרא אופרטור השמה.",
      do=hide("i-hl2") + show("i-hl3", "i-t3"), hold=0.3),
    P("אובייקט חדש: בנאי. אובייקט קיים: השמה.", do=hide("i-hl3") + show("i-r1")),
    P("ושימו לב: סימן השוויון בשורה שמצהירה על משתנה הוא **אתחול**, לא השמה.", do=show("i-r2"), hold=0.4),
], stage=f'<div class="cx-stack">{code_idea}</div>',
   panel=st.card("i-q", "ex", "האובייקט בצד שמאל: נוצר עכשיו, או כבר קיים?")
         + st.card("i-r1", "rule", "🔑 <b>אובייקט חדש = בנאי. אובייקט קיים = השמה.</b>")
         + st.card("i-r2", "trap", "⚠️ <code>S b = a;</code> היא אתחול: בנאי העתקה, לא השמה"))

ex1 = Scene("ex1", "שורה אחרי שורה", [
    P("נעקוב אחרי מחלקה בשם <code>S</code>, שכל פעולה שלה מדפיסה אות.",
      say="נעקוב אחרי מחלקה בשם אֶס, שכל פעולה שלה מדפיסה אות.", do=show("a")),
    P("הבנאי הרגיל מדפיס <code>N</code>, בנאי ההעתקה מדפיס <code>C</code>, ואופרטור ההשמה מדפיס <code>A</code>.",
      say=f"הבנאי הרגיל מדפיס {N}, בנאי ההעתקה מדפיס {C}, ואופרטור ההשמה מדפיס {A}.", do=show("a1-c", "ao")),
    P("<code>S x;</code> אובייקט חדש, בלי אובייקט להעתיק ממנו. בנאי רגיל, ומודפס <code>N</code>.",
      say=f"אֶס {L['x']}: אובייקט חדש, בלי אובייקט להעתיק ממנו. בנאי רגיל, ומודפס {N}.", do=step("a", 7, 0)),
    P("<code>S y(x);</code> אובייקט חדש, שנבנה כהעתק של <code>x</code>. בנאי העתקה: <code>C</code>.",
      say=f"אֶס {L['y']}, ובסוגריים {L['x']}: אובייקט חדש, שנבנה כהעתק של {L['x']}. בנאי העתקה, {C}.",
      do=step("a", 8, 1, 7)),
    P("<code>S z = y;</code> יש כאן סימן שוויון, אבל <code>z</code> נוצר בשורה הזאת.",
      say=f"אֶס {L['z']} שווה {L['y']}: יש כאן סימן שוויון, אבל {L['z']} נוצר בשורה הזאת.",
      do=hide("a-hl8") + show("a-hl9")),
    P("לכן זה בנאי העתקה, ולא השמה. עוד <code>C</code>.", say=f"לכן זה בנאי העתקה, ולא השמה. עוד {C}.",
      do=show("a-t9", "ao-o2"), hold=0.3),
    P("<code>y = z;</code> שני האובייקטים כבר קיימים. זו השמה, ומודפס <code>A</code>.",
      say=f"{L['y']} שווה {L['z']}: שני האובייקטים כבר קיימים. זו השמה, ומודפס {A}.", do=step("a", 10, 3, 9)),
    P("<code>S v;</code> עוד אובייקט חדש בלי מקור: בנאי רגיל, <code>N</code>.",
      say=f"אֶס {L['v']}: עוד אובייקט חדש בלי מקור. בנאי רגיל, {N}.", do=step("a", 11, 4, 10)),
    P("<code>v = x;</code> הפעם <code>v</code> כבר קיים, ולכן השמה: <code>A</code>.",
      say=f"ו{L['v']} שווה {L['x']}: הפעם {L['v']} כבר קיים, ולכן השמה, {A}.", do=step("a", 12, 5, 11), hold=0.3),
    P("הפלט כולו: <code>N C C A N A</code>.", say=f"הפלט כולו: {N}, {C}, {C}, {A}, {N}, {A}.",
      do=hide("a-hl12") + show("a2-c")),
    P("ושתי השורות עם סימן השוויון קיבלו פעולות שונות: אחת בנאי העתקה, והשנייה השמה.", hold=0.4),
], stage=f'<div class="cx-stack">{code1}{out1}</div>',
   panel=st.card("a1-c", "ex", "<code>N</code> בנאי רגיל &nbsp; <code>C</code> בנאי העתקה &nbsp; <code>A</code> השמה")
         + st.card("a2-c", "rule", "🔑 <code>S z = y;</code> בנאי העתקה, <code>y = z;</code> השמה"))

trap = Scene("trap", "שתי מלכודות", [
    P("עכשיו שתי מלכודות. אותה מחלקה <code>S</code>, ופונקציה <code>show</code> שמקבלת <code>S</code> **לפי ערך**.",
      say="עכשיו שתי מלכודות. אותה מחלקה אֶס, ופונקציה בשם שׁוֹאוּ שמקבלת אֶס לפי ערך.", do=show("b", "bo")),
    P("<code>S x;</code> בנאי רגיל, <code>N</code>.", say=f"אֶס {L['x']}: בנאי רגיל, {N}.",
      do=show("b-hl3", "b-t3", "bo-o0")),
    P("<code>S y = x;</code> המלכודת הראשונה: סימן שוויון, אבל <code>y</code> חדש. בנאי העתקה, <code>C</code>.",
      say=f"אֶס {L['y']} שווה {L['x']}. המלכודת הראשונה: סימן שוויון, אבל {L['y']} חדש. בנאי העתקה, {C}.",
      do=step("b", 4, 1, 3)),
    P("<code>y = x;</code> אותו סימן, אבל עכשיו <code>y</code> כבר קיים: השמה, <code>A</code>.",
      say=f"{L['y']} שווה {L['x']}: אותו סימן, אבל עכשיו {L['y']} כבר קיים. השמה, {A}.", do=step("b", 5, 2, 4)),
    P("כלומר מה שקובע הוא לא הסימן, אלא אם השורה מצהירה על משתנה חדש.", do=show("b1-c"), hold=0.3),
    P("והמלכודת השנייה: הקריאה <code>show(y);</code>",
      say=f"והמלכודת השנייה: הקריאה לשׁוֹאוּ, ובסוגריים {L['y']}.", do=hide("b-hl5") + show("b-hl6")),
    P("הפרמטר <code>s</code> הוא אובייקט **חדש**, שנבנה כהעתק של <code>y</code>.",
      say=f"הפרמטר {L['s']} הוא אובייקט חדש, שנבנה כהעתק של {L['y']}.", do=show("b-hl1")),
    P("לכן נקרא בנאי העתקה, <code>C</code>, עוד לפני שגוף הפונקציה רץ.",
      say=f"לכן נקרא בנאי העתקה, {C}, עוד לפני שגוף הפונקציה רץ.", do=show("b-t6", "bo-o3")),
    P("ורק אחר כך הגוף מדפיס את הקו האנכי.", do=show("bo-o4")),
    P("אילו הפרמטר היה הפניה, לא היה נוצר אובייקט חדש, ולא הייתה העתקה. על זה נרחיב ברמה הבאה.",
      do=hide("b-hl1", "b-hl6") + show("b2-c"), hold=0.4),
], stage=f'<div class="cx-stack">{code2}{out2}</div>',
   panel=st.card("b1-c", "rule", "🔑 מצהירים על משתנה חדש? בנאי. לא? השמה.")
         + st.card("b2-c", "trap", "⚠️ פרמטר לפי ערך, <code>show(S s)</code>, נבנה בבנאי העתקה"))

exam = Scene("exam", "שאלה ממבחן", [
    P("שאלה ממבחן: בכמה שורות בקטע הקוד הזה יש שגיאות?", do=show("e")),
    P("המחלקה <code>A</code> ריקה. אין בה בנאי, אין בנאי העתקה, ואין אופרטור השמה.",
      say="המחלקה אֵיי ריקה לגמרי. אין בה בנאי, אין בנאי העתקה, ואין אופרטור השמה.", do=show("e-hl1")),
    P("הרבה עונים שהשורות שמעתיקות לא יתקמפלו, כי אף אחד לא כתב בנאי העתקה. זו המלכודת.", do=show("e1-c")),
    P("אם לא כתבתם בנאי העתקה או אופרטור השמה, הקומפיילר כותב אותם בעצמו.", do=show("e2-c"), hold=0.3),
    P("עכשיו מסווגים. <code>A a;</code> בנאי ברירת מחדל, שגם אותו יצר הקומפיילר.",
      say="עכשיו מסווגים. השורה הראשונה בפונקציה הראשית מגדירה אובייקט חדש: בנאי ברירת מחדל, שגם אותו יצר הקומפיילר.",
      do=hide("e-hl1") + show("e-hl4", "e-t4")),
    P("<code>A b = a;</code> ו-<code>A c(b);</code> יוצרות שני אובייקטים חדשים: בנאי העתקה, פעמיים.",
      say="השורה השנייה והשלישית יוצרות שני אובייקטים חדשים, ולכן שתיהן קוראות לבנאי העתקה.",
      do=hide("e-hl4") + show("e-hl5", "e-hl6", "e-t5", "e-t6")),
    P("<code>a = b;</code> השמה בין אובייקטים קיימים, דרך אופרטור ההשמה שנוצר אוטומטית.",
      say="והשורה הרביעית היא השמה בין אובייקטים קיימים, דרך אופרטור ההשמה שנוצר אוטומטית.",
      do=hide("e-hl5", "e-hl6") + show("e-hl7", "e-t7")),
    P("כל שורה קוראת לפונקציה שקיימת, ולכן אין אף שגיאה. התשובה: אפס.", do=hide("e-hl7") + show("q-ok-a"), hold=0.3),
    P("כל תשובה אחרת סופרת שורת העתקה או השמה כשגיאה.", do=show("q-x-b", "q-x-c", "q-x-d")),
    P("וזכרו: העתקה שהקומפיילר כתב לא מדפיסה כלום, אבל היא כן קורית.", hold=0.5),
], stage=f'<div class="cx-stack">{code_ex}'
         + st.card("e1-c", "trap", "⚠️ &quot;אין בנאי העתקה, אז ההעתקה לא תתקמפל&quot;")
         + st.card("e2-c", "rule", "🔑 לא כתבתם? הקומפיילר כותב בנאי העתקה והשמה") + '</div>',
   panel=f'<div class="qstem"><span class="qid">{Q["id"]}</span>בכמה שורות בקטע הקוד הבא יש שגיאות?</div>'
         + st.options("q", OPTS))

recap = Scene("recap", "סיכום", [
    P("לסיכום: בכל שורה שואלים אם האובייקט בצד שמאל נוצר עכשיו.", do=show("r-1", "r-t1", "r-t2", "r-t3")),
    P("נוצר עכשיו מאובייקט אחר: בנאי העתקה. כבר קיים: השמה.", do=show("r-2")),
    P("סימן שוויון בשורת הצהרה הוא אתחול, ופרמטר לפי ערך נבנה בבנאי העתקה.", do=show("r-3")),
    P("ובלי בנאי העתקה משלכם, הקומפיילר כותב אחד בשבילכם. נתראה ברמה הבאה.", do=show("r-4"), hold=0.6),
], stage=f'<div class="cx-stack">{cx.code("r", IDEA, tags={1: "copy", 2: "copy", 3: "assign"}, numbers=False, size=40)}</div>',
   panel=st.card("r-1", "rule", "🔑 האובייקט בצד שמאל: חדש או קיים?")
         + st.card("r-2", "rule", "🔑 חדש = בנאי העתקה, קיים = השמה")
         + st.card("r-3", "trap", "⚠️ <code>S b = a;</code> ופרמטר לפי ערך: בנאי העתקה")
         + st.card("r-4", "ex", "הקומפיילר יוצר בנאי העתקה והשמה אם לא כתבתם"))

VIDEO = Video("K01", "copy_control", "בנאי העתקה או השמה?", [title, idea, ex1, trap, exam, recap],
              bank={"25B-A-Q14": "a"})
