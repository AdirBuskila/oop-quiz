# -*- coding: utf-8 -*-
"""O03 · הדפסה וקלט בזרמים — video script (build: tools/video/vid.py O03).

Source: courses/operators/C03.js (lesson + goal). Exam anchor: 23B-A-Q13 (three claimed equivalences: cout << a1 vs
operator<<(cout, a1); cin >> a1 vs operator>>(a1, cin); cout << a1 << a2 vs the nested call; how many are true? 2;
key c), which no guided quiz uses. The plan's candidate 18A-A-Q22 (the return type of operator<< for cout << x << x)
was left out on purpose: it asks the same thing as the C03 quiz item on the four operator<< signatures.
Twin check: 23B-A-Q13 is not the boss 19A-B-Q23 (where must operator<< live) nor its twin 19A-C-Q8; 21B-B-Q3 and
18A-B-Q23 (twins of that boss item) are not used.
Avoided on purpose: the five C03 quiz items (P{1,2} printed as (1,2)(3,4); which operator<< signature allows
chaining; a member operator<< used as x << cout; reading P from an istringstream; x.get() vs x.v), and the boss items.
Worked examples use a new class Frac (n/d): a friend operator<< printed in a chain, read as nested calls, and a
friend operator>> that reads "5/8" (the object by non-const reference).
Every output and compile verdict below comes from clang++ (w_code, cached in videos/cpp_cache/).
"""
from vid import P, Scene, Video, show, hide, BANK
import stage as st
import w_code as cx
import w_operators as ox
from w_code import LET as L

# ---------------------------------------------------------------- programs (verified)
FRAC = """class Frac {
    int n, d;
public:
    Frac(int a, int b) : n(a), d(b) {}
    friend ostream& operator<<(ostream& os, const Frac& f);
};
ostream& operator<<(ostream& os, const Frac& f) {
    return os << f.n << "/" << f.d;
}
int main() {
    Frac h(1, 2), t(3, 4);
    cout << h << " , " << t;
}"""
OUT1 = cx.run(FRAC).split()
assert OUT1 == ["1/2", ",", "3/4"]
# the chain is nested calls: the inner call returns the stream, which is the left operand of the next one
NEST = FRAC.replace('cout << h << " , " << t;', 'operator<<(operator<<(operator<<(cout, h), " , "), t);')
assert cx.run(NEST) == cx.run(FRAC)
# without friend the free function cannot read n and d
assert not cx.compiles(FRAC.replace("    friend ostream& operator<<(ostream& os, const Frac& f);\n", ""))

FRAC_IN = """#include <sstream>
class Frac {
    int n, d;
public:
    Frac() : n(0), d(1) {}
    Frac(int a, int b) : n(a), d(b) {}
    friend istream& operator>>(istream& is, Frac& f);
    friend ostream& operator<<(ostream& os, const Frac& f);
};
istream& operator>>(istream& is, Frac& f) {
    char slash;
    return is >> f.n >> slash >> f.d;
}
ostream& operator<<(ostream& os, const Frac& f) {
    return os << f.n << "/" << f.d;
}
int main() {
    istringstream in("5/8");
    Frac f;
    in >> f;
    cout << f;
}"""
OUT2 = cx.run(FRAC_IN).split()
assert OUT2 == ["5/8"]
# the object is changed by the read: a const reference does not compile
assert not cx.compiles(FRAC_IN.replace("operator>>(istream& is, Frac& f)", "operator>>(istream& is, const Frac& f)"))

# exam 23B-A-Q13
Q = BANK["23B-A-Q13"]
assert Q["correctId"] == "c" and [o["value"] for o in Q["options"]][2] == "2"
A_CLS = """struct A { int v; };
ostream& operator<<(ostream& os, const A& a) { return os << "A" << a.v << " "; }
istream& operator>>(istream& is, A& a) { return is >> a.v; }
"""
RUN = A_CLS + "int main() {\n    A a1{1}, a2{2};\n    %s\n}"
# claim 1: the same call
assert cx.run(RUN % "cout << a1;") == cx.run(RUN % "operator<<(cout, a1);") == "A1"
# claim 2: the stream is the FIRST parameter; operator>>(a1, cin) does not compile (checked in a function never run)
GET = A_CLS + "void g(A& a1) {\n    %s\n}\nint main() {}"
assert cx.compiles(GET % "cin >> a1;") and cx.compiles(GET % "operator>>(cin, a1);")
assert not cx.compiles(GET % "operator>>(a1, cin);")
# claim 3: the chain is the nested call
assert cx.run(RUN % "cout << a1 << a2;") == cx.run(RUN % "operator<<(operator<<(cout, a1), a2);") == "A1 A2"
TRUE = [True, False, True]
assert sum(TRUE) == 2
EXQ = """// א
cout << a1;
operator<<(cout, a1);
// ב
cin >> a1;
operator>>(a1, cin);
// ג
cout << a1 << a2;
operator<<(operator<<(cout, a1), a2);"""
OPTS = [(o["id"], o["value"]) for o in Q["options"]]

# ---------------------------------------------------------------- stage pieces
idea_tab = ox.rewrite("i", [("cout << f", "operator<<(cout, f)"), ("cin >> f", "operator>>(cin, f)")], size=38)
SIG = "ostream& operator<<(ostream& os, const Frac& f)"
code_sig = cx.code("s", SIG, numbers=False, size=30)
code1 = cx.code("a", FRAC, tags={5: ("friend: גישה ל-n ו-d", "ok"), 8: ("מחזירה את os", "copy")}, size=23)
out1 = cx.outstrip("ao", OUT1)
nest = ox.rewrite("n", [("cout << h", "operator<<(cout, h)  →  cout"),
                        ('cout << " , "', 'operator<<(cout, " , ")  →  cout'),
                        ("cout << t", "operator<<(cout, t)  →  cout")], head=("שלב", "הקריאה והתוצאה"), size=26)
code2 = cx.code("b", FRAC_IN, tags={10: ("Frac& בלי const", "assign"), 12: ("מחזירה את is", "copy")}, size=22)
out2 = cx.outstrip("bo", OUT2)
code_ex = cx.code("e", EXQ, tags={3: ("✓", "ok"), 6: ("✗", "bad"), 9: ("✓", "ok")}, numbers=False, size=30)

F = L["f"]
COUT, CIN, OST = "סִי אָאוּט", "סִי אִין", "אוֹסְטְרִים"


# ---------------------------------------------------------------- scenes
title = Scene("title", "", [
    P("בסרטון הזה נלמד להעמיס את אופרטור ההדפסה ואת אופרטור הקלט עבור מחלקה משלנו."),
    P("נבין למה הם תמיד פונקציות חיצוניות, ולמה הם מחזירים את הזרם."),
    P("ובסוף נפתור שאלה אמיתית ממבחן.", hold=0.4),
], stage='<div class="kicker">O03 · העמסת אופרטורים והמרות</div><h1>הדפסה וקלט בזרמים</h1>'
         '<p>לכתוב ולזהות operator&lt;&lt; ו-operator&gt;&gt; תקינים, ולהסביר למה הם חיצוניים.</p>', layout="title")

idea = Scene("idea", "הרעיון", [
    P("בביטוי <code>cout << f</code>, מי האופרנד השמאלי? לא האובייקט שלנו, אלא <code>cout</code>.",
      say=f"בביטוי {COUT}, חץ חץ, {F}, מי האופרנד השמאלי? לא האובייקט שלנו, אלא {COUT}.", do=show("i-r0")),
    P("<code>cout</code> הוא אובייקט מטיפוס <code>ostream</code>, ואת המחלקה הזאת אנחנו לא כותבים.",
      say=f"{COUT} הוא אובייקט מטיפוס {OST}, ואת המחלקה הזאת אנחנו לא כותבים."),
    P("לכן זו לא יכולה להיות פונקציה חברה שלנו. זו פונקציה חיצונית, והזרם הוא הפרמטר הראשון.",
      do=show("i-c0", "i-1")),
    P("אותו דבר בקלט: <code>cin >> f</code> הוא קריאה לפונקציה חיצונית, עם <code>cin</code> כפרמטר ראשון.",
      say=f"אותו דבר בקלט: {CIN}, חץ חץ ימינה, {F}, הוא קריאה לפונקציה חיצונית, עם {CIN} כפרמטר ראשון.",
      do=show("i-r1", "i-c1"), hold=0.3),
    P("זו החתימה של אופרטור ההדפסה. הזרם עובר בהפניה, כי אי אפשר להעתיק זרם.", do=show("s", "i-2")),
    P("האובייקט עובר בהפניה קבועה, כי הדפסה לא משנה אותו. והפונקציה מחזירה את הזרם, בהפניה.",
      do=show("i-3"), hold=0.4),
], stage=f'<div class="cx-stack">{idea_tab}<div id="s" class="h">{code_sig}</div></div>',
   panel=st.card("i-1", "rule", "🔑 השמאלי הוא הזרם: פונקציה חיצונית")
         + st.card("i-2", "ex", "<code>ostream&amp;</code>: זרם תמיד בהפניה")
         + st.card("i-3", "ex", "<code>const Frac&amp;</code>: הדפסה לא משנה"))

ex1 = Scene("ex1", "הדפסה בשרשרת", [
    P("נכתוב הדפסה למחלקה <code>Frac</code>, שבר עם מונה ומכנה פרטיים.",
      say="נכתוב הדפסה למחלקה פְרַאק, שבר עם מונה ומכנה פרטיים.", do=show("a")),
    P("הפונקציה קוראת את השדות הפרטיים, ולכן המחלקה מכריזה עליה כ-friend.",
      say="הפונקציה קוראת את השדות הפרטיים, ולכן המחלקה מכריזה עליה כפְרֶנְד.", do=show("a-hl5", "a-t5")),
    P("בגוף, היא מדפיסה לתוך <code>os</code>, ומחזירה את <code>os</code> עצמו.",
      say="בגוף, היא מדפיסה לתוך אוֹ אֶס, ומחזירה את אוֹ אֶס עצמו.", do=hide("a-hl5") + show("a-hl8", "a-t8")),
    P("ב-<code>main</code> יש שרשרת של שלוש הדפסות. הן מחושבות משמאל לימין.",
      say="בפונקציה הראשית יש שרשרת של שלוש הדפסות. הן מחושבות משמאל לימין.",
      do=hide("a-hl8") + show("a-hl12", "ao")),
    P("קודם <code>cout << h</code>: מודפס חצי, והקריאה מחזירה את <code>cout</code>.",
      say=f"קודם {COUT} חץ חץ אֵייץ': מודפס אחת חלקי שתיים, והקריאה מחזירה את {COUT}.", do=show("ao-o0")),
    P("ה-<code>cout</code> שחזר הוא האופרנד השמאלי של ההדפסה הבאה: הפסיק.",
      say=f"ה{COUT} שחזר הוא האופרנד השמאלי של ההדפסה הבאה: הפסיק.", do=show("ao-o1")),
    P("ושוב הוחזר <code>cout</code>, והוא מדפיס את <code>t</code>: שלוש חלקי ארבע.",
      say=f"ושוב הוחזר {COUT}, והוא מדפיס את טִי: שלוש חלקי ארבע.", do=show("ao-o2"), hold=0.3),
    P("השרשרת עובדת רק כי כל קריאה מחזירה את הזרם שקיבלה.", do=hide("a-hl12") + show("a1-c"), hold=0.4),
], stage=f'<div class="cx-stack">{code1}{out1}</div>',
   panel=st.card("a1-c", "rule", "🔑 מחזירים את <code>os</code>: התוצאה היא השמאלי של ההדפסה הבאה"))

ex2 = Scene("ex2", "השרשרת כקריאות", [
    P("אפשר לכתוב את אותה שרשרת כקריאות מפורשות. כל שלב מקבל את הזרם מהשלב הקודם.", do=show("n")),
    P("השלב הראשון: <code>operator<<(cout, h)</code>, והתוצאה היא <code>cout</code>.",
      say=f"השלב הראשון: אופרטור חץ חץ, של {COUT} ואֵייץ'. והתוצאה היא {COUT}.", do=show("n-r0", "n-c0")),
    P("השלב השני מקבל את התוצאה הזאת כפרמטר ראשון, ומדפיס את הפסיק.", do=show("n-r1", "n-c1")),
    P("והשלישי מדפיס את <code>t</code>. כלומר השרשרת היא קריאות מקוננות, והפנימית מתבצעת ראשונה.",
      say="והשלישי מדפיס את טִי. כלומר השרשרת היא קריאות מקוננות, והפנימית מתבצעת ראשונה.",
      do=show("n-r2", "n-c2", "n1-c")),
    P("הרצנו את שתי הצורות, השרשרת והקריאות המקוננות, וקיבלנו בדיוק אותו פלט.", hold=0.4),
], stage=f'<div class="cx-stack">{nest}'
         + st.card("n1-c", "rule", "🔑 <code>cout &lt;&lt; a &lt;&lt; b</code> = <code>operator&lt;&lt;(operator&lt;&lt;(cout, a), b)</code>")
         + '</div>')

ex3 = Scene("ex3", "קלט", [
    P("עכשיו קלט. אופרטור הקלט נראה כמו תמונת מראה של ההדפסה.", do=show("b")),
    P("הזרם הוא <code>istream</code>, והוא שוב הפרמטר הראשון, ושוב מוחזר בהפניה.",
      say="הזרם הוא אִיסְטְרִים, והוא שוב הפרמטר הראשון, ושוב מוחזר בהפניה.", do=show("b-hl12", "b-t12")),
    P("אבל האובייקט עובר בהפניה בלי <code>const</code>, כי הקריאה כותבת לתוכו.",
      say="אבל האובייקט עובר בהפניה בלי קוֹנְסְט, כי הקריאה כותבת לתוכו.",
      do=hide("b-hl12") + show("b-hl10", "b-t10")),
    P("עם <code>const</code> זו הייתה שגיאת קומפילציה: אי אפשר לקרוא לתוך אובייקט קבוע.",
      say="עם קוֹנְסְט זו הייתה שגיאת קומפילציה: אי אפשר לקרוא לתוך אובייקט קבוע.", do=show("b1-c")),
    P("כאן הקלט הוא הטקסט חמש, לוכסן, שמונה. הפונקציה קוראת מונה, את הלוכסן, ומכנה.",
      do=hide("b-hl10") + show("b-hl20")),
    P("ואחר כך ההדפסה מראה שהשבר נקרא נכון: חמש חלקי שמונה.",
      do=hide("b-hl20") + show("b-hl21", "bo", "bo-o0"), hold=0.4),
], stage=f'<div class="cx-stack">{code2}</div>',
   panel=f'<div class="cx-stack">{out2}</div>' + st.card("b1-c", "trap", "⚠️ קלט: <code>Frac&amp;</code> בלי <code>const</code>, כי הקריאה משנה אותו"))

exam = Scene("exam", "שאלה ממבחן", [
    P("שאלה ממבחן: יש שלוש טענות, שכל אחת אומרת ששתי שורות שקולות. כמה מהן נכונות?", do=show("e")),
    P("טענה א: <code>cout << a1</code> שקול ל-<code>operator<<(cout, a1)</code>.",
      say=f"טענה אָלֶף: {COUT} חץ חץ {L['a']} אחת, שקול לאופרטור חץ חץ של {COUT} ו{L['a']} אחת.",
      do=show("e-hl2", "e-hl3")),
    P("זה בדיוק מה שראינו: הזרם הוא הפרמטר הראשון. הטענה נכונה.", do=show("e-t3"), hold=0.2),
    P("טענה ב: <code>cin >> a1</code> מול <code>operator>>(a1, cin)</code>. כאן הסדר הפוך.",
      say=f"טענה בֵּית: {CIN} חץ חץ {L['a']} אחת, מול אופרטור חץ חץ של {L['a']} אחת ו{CIN}. כאן הסדר הפוך.",
      do=hide("e-hl2", "e-hl3") + show("e-hl5", "e-hl6")),
    P("הזרם הוא האופרנד השמאלי, ולכן הוא הפרמטר הראשון. בסדר הזה הקריאה בכלל לא מתקמפלת. הטענה שגויה.",
      do=show("e-t6"), hold=0.2),
    P("טענה ג: השרשרת שקולה לקריאות המקוננות, כי כל קריאה מחזירה את הזרם. נכונה.",
      say="טענה גִּימֶל: השרשרת שקולה לקריאות המקוננות, כי כל קריאה מחזירה את הזרם. נכונה.",
      do=hide("e-hl5", "e-hl6") + show("e-hl8", "e-hl9", "e-t9")),
    P("שתי טענות נכונות, ולכן התשובה: שתיים.", do=hide("e-hl8", "e-hl9") + show("q-ok-c"), hold=0.3),
    P("מי שענה שלוש לא שם לב לסדר הפרמטרים בקלט. ומי שענה אחת פספס שהשרשרת היא קריאות מקוננות.",
      do=show("q-x-d", "q-x-b", "q-x-a"), hold=0.5),
], stage=f'<div class="cx-stack">{code_ex}</div>',
   panel=f'<div class="qstem"><span class="qid">{Q["id"]}</span><code>a1</code> ו-<code>a2</code> אובייקטים של '
         f'מחלקה. כמה מהטענות נכונות?</div>' + st.options("q", OPTS))

recap = Scene("recap", "סיכום", [
    P("לסיכום: בהדפסה ובקלט הזרם הוא האופרנד השמאלי, ולכן האופרטור הוא פונקציה חיצונית.",
      do=show("r-1", "r-r0", "r-c0")),
    P("הזרם הוא הפרמטר הראשון, תמיד בהפניה, והפונקציה מחזירה אותו כדי שאפשר יהיה לשרשר.", do=show("r-2")),
    P("בהדפסה האובייקט עובר כהפניה קבועה, ובקלט כהפניה רגילה, כי הוא משתנה.", do=show("r-3")),
    P("ו-friend צריך רק אם הפונקציה ניגשת לשדות פרטיים. נתראה ברמה הבאה.",
      say="ופְרֶנְד צריך רק אם הפונקציה ניגשת לשדות פרטיים. נתראה ברמה הבאה.", do=show("r-4"), hold=0.6),
], stage=f'<div class="cx-stack">{ox.rewrite("r", [("cout << a << b", "operator<<(operator<<(cout, a), b)")], size=30)}</div>',
   panel=st.card("r-1", "rule", "🔑 הזרם משמאל: פונקציה חיצונית")
         + st.card("r-2", "rule", "🔑 מקבלים ומחזירים <code>ostream&amp;</code>")
         + st.card("r-3", "ex", "הדפסה: <code>const X&amp;</code>. קלט: <code>X&amp;</code>")
         + st.card("r-4", "trap", "⚠️ <code>friend</code> רק לגישה לשדות פרטיים"))

VIDEO = Video("O03", "operators", "הדפסה וקלט בזרמים", [title, idea, ex1, ex2, ex3, exam, recap],
              bank={"23B-A-Q13": "c"})
