# -*- coding: utf-8 -*-
"""O01 · אופרטור כפונקציה חברה — video script (build: tools/video/vid.py O01).

Source: courses/operators/C01.js (lesson + goal). Exam anchor: 18A-B-Q22 (class X{}; class Y{}; `x + y;` — what to
add? an operator+ inside X that takes a Y; key a), which no guided quiz uses. The plan's candidate 25B-A-Q7 (friend
operator+ on Complex) was left out on purpose: its operator is not a member, so it teaches the next level, not this one.
Avoided on purpose: the five C01 quiz programs (V with a(3), b(4) and an explicit a.operator+(c); the (a += b) += c
chain; `5 + a` with a member; the four operator* declarations; a - b - c on strings) and every C07 boss item
(18A-B-Q7 and its twins 19A-C-Q21 / 18A-C-Q7, 19A-B-Q23, 22B-B-Q11, 21S-B-Q16, 21B-A-Q7, 22B-B-Q15).
Worked examples use a new struct N: a member operator- that prints which object is `this` (a - b vs b.operator-(a)),
a unary minus, and + vs += (+ leaves the left operand alone, += changes it and returns *this).
Every output and compile verdict below comes from clang++ (w_code, cached in videos/cpp_cache/).
"""
from vid import P, Scene, Video, show, hide, BANK
import re
import stage as st
import w_code as cx
import w_operators as ox
from w_code import LET as L

# ---------------------------------------------------------------- programs (verified)
IDEA_ROWS = [("a + b", "a.operator+(b)"), ("a - b", "a.operator-(b)"), ("a += b", "a.operator+=(b)"),
             ("-a", "a.operator-()")]

N1 = """struct N {
    int v;
    N(int x) : v(x) {}
    int operator-(const N& o) const {
        cout << "this=" << v << " ";
        return v - o.v;
    }
};
int main() {
    N a(10), b(3);
    int r1 = a - b;
    int r2 = b.operator-(a);
    cout << r1 << " " << r2;
}"""
OUT1 = cx.run(N1).split()
assert OUT1 == ["this=10", "this=3", "7", "-7"]
# a - b and a.operator-(b) are the same call
assert cx.run(N1.replace("int r1 = a - b;", "int r1 = a.operator-(b);")) == cx.run(N1)
assert cx.run(N1.replace("int r2 = b.operator-(a);", "int r2 = b - a;")) == cx.run(N1)

N2 = """struct N {
    int v;
    N(int x) : v(x) {}
    N operator-() const { return N(-v); }
    int operator-(const N& o) const { return v - o.v; }
};
int main() {
    N a(4), b(1);
    N m = -a;
    int d = a - b;
    cout << m.v << " " << d;
}"""
OUT2 = cx.run(N2).split()
assert OUT2 == ["-4", "3"]
# the parameter count decides: a member with no parameter is unary, with one is binary; two do not compile
TWO = "struct N { int v; int operator-(const N& p, const N& q) const { return 0; } };\nint main() {}"
assert not cx.compiles(TWO)
assert any("must be a unary or binary operator" in e for e in cx.errors(TWO))

N3 = """struct N {
    int v;
    N(int x) : v(x) {}
    N operator+(const N& o) const { return N(v + o.v); }
    N& operator+=(const N& o) { v += o.v; return *this; }
};
int main() {
    N a(5), b(2);
    N c = a + b;
    cout << a.v << " " << c.v << " ";
    a += b;
    cout << a.v;
}"""
OUT3 = cx.run(N3).split()
assert OUT3 == ["5", "7", "7"]
# const on operator+ is real: + must not change a (removing const changes nothing here, adding a change breaks const)
assert not cx.compiles(N3.replace("{ return N(v + o.v); }", "{ v += o.v; return *this; }"))

# exam 18A-B-Q22
Q = BANK["18A-B-Q22"]
EX = re.search(r"```cpp\n(.*?)\n```", Q["question"], re.S).group(1)
assert Q["correctId"] == "a"
OPTS = [(o["id"], re.sub(r"`([^`]+)`", r"<code>\1</code>", o["value"])) for o in Q["options"]]
MAIN = "int main() {\n    X x;\n    Y y;\n    x + y;\n}"
assert "x + y;" in EX and EX.startswith("class X{};\nclass Y{};")
assert not cx.compiles("class X{};\nclass Y{};\n" + MAIN)                                           # as printed
OPT_SRC = {
    "a": "class Y;\nclass X { public: int operator+(const Y& y) { return 1; } };\nclass Y {};\n",
    "b": "class X;\nclass Y { public: int operator+(const X& x) { return 1; } };\nclass X {};\n",
    "c": "class Y;\nclass X { public: int operator+(const X& p, const Y& q) { return 1; } };\nclass Y {};\n",
    "d": "class X;\nclass Y { public: int operator+(const X& p, const Y& q) { return 1; } };\nclass X {};\n",
}
VERDICT = {k: cx.compiles(v + MAIN) for k, v in OPT_SRC.items()}
assert VERDICT == {"a": True, "b": False, "c": False, "d": False}
assert cx.compiles(OPT_SRC["b"] + MAIN.replace("x + y;", "y + x;"))      # Y's member fits y + x, the other order

# ---------------------------------------------------------------- stage pieces
idea_tab = ox.rewrite("i", IDEA_ROWS, size=40)
code1 = cx.code("a", N1, tags={4: ("<span class=opx-c>this</span> = האופרנד השמאלי", "ctor"),
                               11: ("a.operator-(b)", "ok"), 12: ("this = b", "ok")}, size=27)
out1 = cx.outstrip("ao", OUT1)
code2 = cx.code("b", N2, tags={4: ("אונרי", "ctor"), 5: ("בינארי", "copy")}, size=26)
out2 = cx.outstrip("bo", OUT2)
code3 = cx.code("c", N3, tags={4: ("לא משנה את a", "ok"), 5: ("משנה את a", "assign")}, size=24)
out3 = cx.outstrip("co", OUT3)
code_ex = cx.code("e", EX, tags={6: ("x.operator+(y)", "ok")}, size=34)

A, B = L["a"], L["b"]
PLUS = "פלוס"


# ---------------------------------------------------------------- scenes
title = Scene("title", "", [
    P("בסרטון הזה נלמד לקרוא ביטוי כמו a פלוס b כקריאה לפונקציה.",
      say=f"בסרטון הזה נלמד לקרוא ביטוי כמו {A} פלוס {B} כקריאה לפונקציה."),
    P("נראה מי הפרמטר של אופרטור שמוגדר בתוך המחלקה, ומי האובייקט שעליו הוא נקרא."),
    P("ובסוף נפתור שאלה אמיתית ממבחן.", hold=0.4),
], stage='<div class="kicker">O01 · העמסת אופרטורים והמרות</div><h1>אופרטור כפונקציה חברה</h1>'
         '<p>לקרוא ביטוי כמו a + b כקריאה לפונקציה, ולדעת מה הפרמטרים של אופרטור חבר.</p>', layout="title")

idea = Scene("idea", "הרעיון", [
    P("אופרטור הוא פונקציה רגילה עם שם מיוחד: המילה <code>operator</code> ואחריה הסימן.",
      say="אופרטור הוא פונקציה רגילה עם שם מיוחד: המילה אופרטור, ואחריה הסימן."),
    P("כשהאופרטור מוגדר בתוך המחלקה, כפונקציה חברה, הביטוי <code>a + b</code> הוא קיצור של קריאה.",
      say=f"כשהאופרטור מוגדר בתוך המחלקה, כפונקציה חברה, הביטוי {A} {PLUS} {B} הוא קיצור של קריאה.",
      do=show("i", "i-r0")),
    P("הקריאה היא <code>a.operator+(b)</code>: הפונקציה נקראת על <code>a</code>, ו-<code>b</code> נשלח כפרמטר.",
      say=f"הקריאה היא {A}, נקודה, אופרטור {PLUS}, ובסוגריים {B}. הפונקציה נקראת על {A}, ו{B} נשלח כפרמטר.",
      do=show("i-c0")),
    P("כלומר האופרנד השמאלי הוא האובייקט עצמו, <code>this</code>, והאופרנד הימני הוא הפרמטר היחיד.",
      say="כלומר האופרנד השמאלי הוא האובייקט עצמו, דִּיס, והאופרנד הימני הוא הפרמטר היחיד.", do=show("i-1")),
    P("אותו דבר במינוס, ובאופרטורים שמשנים את האובייקט, כמו <code>+=</code>.",
      say=f"אותו דבר במינוס, ובאופרטורים שמשנים את האובייקט, כמו {PLUS} שווה.",
      do=show("i-r1", "i-c1", "i-r2", "i-c2"), hold=0.3),
    P("ואופרטור אונרי, עם אופרנד אחד כמו <code>-a</code>, נקרא על האובייקט בלי שום פרמטר.",
      say=f"ואופרטור אונרי, עם אופרנד אחד כמו מינוס {A}, נקרא על האובייקט בלי שום פרמטר.",
      do=show("i-r3", "i-c3", "i-2")),
    P("אז את מספר הפרמטרים של אופרטור חבר קל לספור: מספר האופרנדים, פחות אחד.", do=show("i-3"), hold=0.4),
], stage=f'<div class="cx-stack">{idea_tab}</div>',
   panel=st.card("i-1", "rule", "🔑 האופרנד השמאלי הוא <code>this</code>, הימני הוא הפרמטר")
         + st.card("i-2", "ex", "אונרי: <code>-a</code> &larr; <code>a.operator-()</code>, בלי פרמטר")
         + st.card("i-3", "rule", "🔑 אופרטור חבר: מספר הפרמטרים = מספר האופרנדים פחות אחד"))

ex1 = Scene("ex1", "מי זה this?", [
    P("נבדוק את זה בתכנית. במבנה <code>N</code> יש אופרטור מינוס חבר, שמדפיס את הערך של <code>this</code>.",
      say="נבדוק את זה בתכנית. במבנה אֶן יש אופרטור מינוס חבר, שמדפיס את הערך של דִּיס.", do=show("a", "ao")),
    P("שימו לב לחתימה: פרמטר אחד בלבד, האופרנד הימני. את השמאלי הפונקציה מכירה בתור <code>this</code>.",
      say="שימו לב לחתימה: פרמטר אחד בלבד, האופרנד הימני. את השמאלי הפונקציה מכירה בתור דִּיס.",
      do=show("a-hl4", "a-t4")),
    P("<code>a - b</code>: האופרנד השמאלי הוא <code>a</code>, ולכן זו הקריאה <code>a.operator-(b)</code>.",
      say=f"{A} מינוס {B}: האופרנד השמאלי הוא {A}, ולכן זו הקריאה {A}, נקודה, אופרטור מינוס, ובסוגריים {B}.",
      do=hide("a-hl4") + show("a-hl11", "a-t11")),
    P("בתוך הפונקציה <code>this</code> הוא <code>a</code>, ולכן מודפס <code>this=10</code>.",
      say=f"בתוך הפונקציה, דִּיס הוא {A}, ולכן מודפס דִּיס שווה עשר.", do=show("ao-o0")),
    P("והתוצאה היא עשר פחות שלוש, כלומר שבע.", hold=0.3),
    P("בשורה הבאה כתבנו את הקריאה במפורש, הפעם על <code>b</code>, עם <code>a</code> כפרמטר.",
      say=f"בשורה הבאה כתבנו את הקריאה במפורש, הפעם על {B}, עם {A} כפרמטר.",
      do=hide("a-hl11") + show("a-hl12", "a-t12")),
    P("עכשיו <code>this</code> הוא <code>b</code>: מודפס <code>this=3</code>, והתוצאה שלוש פחות עשר.",
      say="עכשיו דִּיס הוא בִּי. מודפס דִּיס שווה שלוש, והתוצאה שלוש פחות עשר.", do=show("ao-o1")),
    P("בסוף מודפסות שתי התוצאות: שבע, ומינוס שבע.", do=hide("a-hl12") + show("ao-o2", "ao-o3")),
    P("הקריאה המפורשת היא בדיוק <code>b - a</code>. הסדר קובע מי <code>this</code> ומי הפרמטר.",
      say=f"הקריאה המפורשת היא בדיוק {B} מינוס {A}. הסדר קובע מי דִּיס ומי הפרמטר.", do=show("a1-c"), hold=0.4),
], stage=f'<div class="cx-stack">{code1}{out1}</div>',
   panel=st.card("a1-c", "rule", "🔑 <code>a - b</code> = <code>a.operator-(b)</code><br>"
                                 "<code>b - a</code> = <code>b.operator-(a)</code>"))

ex2 = Scene("ex2", "כמה פרמטרים?", [
    P("לסימן מינוס יש שני תפקידים, ואפשר להעמיס את שניהם באותו מבנה.", do=show("b")),
    P("המינוס האונרי, <code>-a</code>, מקבל אופרנד אחד. לכן בגרסה החברה אין לו אף פרמטר.",
      say=f"המינוס האונרי, מינוס {A}, מקבל אופרנד אחד. לכן בגרסה החברה אין לו אף פרמטר.",
      do=show("b-hl4", "b-t4")),
    P("המינוס הבינארי, <code>a - b</code>, מקבל שני אופרנדים, ולכן בגרסה החברה יש לו פרמטר אחד.",
      say=f"המינוס הבינארי, {A} מינוס {B}, מקבל שני אופרנדים, ולכן בגרסה החברה יש לו פרמטר אחד.",
      do=hide("b-hl4") + show("b-hl5", "b-t5")),
    P("הקומפיילר בוחר ביניהם לפי מספר האופרנדים בביטוי.", do=hide("b-hl5") + show("bo"), hold=0.3),
    P("<code>-a</code> קורא לגרסה בלי הפרמטר ומחזיר מבנה חדש עם מינוס ארבע.",
      say=f"מינוס {A} קורא לגרסה בלי הפרמטר, ומחזיר מבנה חדש עם מינוס ארבע.",
      do=show("b-hl9", "bo-o0")),
    P("<code>a - b</code> קורא לגרסה עם הפרמטר: ארבע פחות אחת, שלוש.",
      say=f"{A} מינוס {B} קורא לגרסה עם הפרמטר: ארבע פחות אחת, שלוש.",
      do=hide("b-hl9") + show("b-hl10", "bo-o1")),
    P("ומה אם נוסיף לאופרטור חבר בינארי עוד פרמטר, כדי שיקבל את שני האופרנדים?", do=hide("b-hl10")),
    P("זו שגיאת קומפילציה: אופרטור חבר עם שני פרמטרים הוא בעצם בעל שלושה אופרנדים, וכזה אין.",
      do=show("b1-c"), hold=0.4),
], stage=f'<div class="cx-stack">{code2}{out2}</div>',
   panel=st.card("b1-c", "trap", "⚠️ אופרטור חבר עם שני פרמטרים: שגיאת קומפילציה. השמאלי כבר <code>this</code>"))

ex3 = Scene("ex3", "פלוס או פלוס שווה", [
    P("עוד הבדל חשוב: מה כל אופרטור עושה לאופרנד השמאלי.", do=show("c", "co")),
    P("<code>operator+</code> מחשב ערך חדש. הוא מסומן <code>const</code>, ולא נוגע ב-<code>this</code>.",
      say="אופרטור פלוס מחשב ערך חדש. הוא מסומן קוֹנְסְט, ולא נוגע בדִּיס.", do=show("c-hl4", "c-t4")),
    P("לכן הוא מחזיר מבנה חדש, לפי ערך.", hold=0.2),
    P("<code>operator+=</code> משנה את <code>this</code>, ומחזיר הפניה אליו עם <code>return *this</code>.",
      say="אופרטור פלוס שווה משנה את דִּיס, ומחזיר הפניה אליו, עם רִיטֶרְן כוכבית דִּיס.",
      do=hide("c-hl4") + show("c-hl5", "c-t5")),
    P("בתכנית: <code>c = a + b</code> נותן ל-<code>c</code> שבע, ו-<code>a</code> נשאר חמש.",
      say=f"בתכנית: {L['c']} שווה {A} {PLUS} {B} נותן ל{L['c']} שבע, ו{A} נשאר חמש.",
      do=hide("c-hl5") + show("c-hl9", "c-hl10", "co-o0", "co-o1")),
    P("ואחרי <code>a += b</code>, האובייקט <code>a</code> עצמו הוא שבע.",
      say=f"ואחרי {A} {PLUS} שווה {B}, האובייקט {A} עצמו הוא שבע.",
      do=hide("c-hl9", "c-hl10") + show("c-hl11", "co-o2")),
    P("פלוס מחזיר תוצאה חדשה, ופלוס שווה משנה את האופרנד השמאלי.", do=hide("c-hl11") + show("c1-c"), hold=0.4),
], stage=f'<div class="cx-stack">{code3}{out3}</div>',
   panel=st.card("c1-c", "rule", "🔑 <code>+</code>: ערך חדש, <code>const</code><br><code>+=</code>: משנה את "
                                 "<code>this</code>, מחזיר <code>*this</code> בהפניה"))

exam = Scene("exam", "שאלה ממבחן", [
    P("שאלה ממבחן: מה צריך להוסיף כדי שהתכנית תעבור קומפילציה?", do=show("e")),
    P("יש שתי מחלקות ריקות, <code>X</code> ו-<code>Y</code>, והשורה <code>x + y</code>.",
      say="יש שתי מחלקות ריקות, אִקְס ווַואי, והשורה אִקְס פלוס וַואי.", do=show("e-hl6")),
    P("קודם קוראים את הביטוי כקריאה. האופרנד השמאלי הוא <code>x</code>, מטיפוס <code>X</code>.",
      say="קודם קוראים את הביטוי כקריאה. האופרנד השמאלי הוא אִקְס הקטן, מהמחלקה אִקְס."),
    P("לכן זו הקריאה <code>x.operator+(y)</code>, והפונקציה צריכה להיות חברה במחלקה <code>X</code>.",
      say="לכן זו הקריאה אִקְס, נקודה, אופרטור פלוס, ובסוגריים וַואי. והפונקציה צריכה להיות חברה במחלקה אִקְס.",
      do=show("e-t6")),
    P("והפרמטר היחיד שלה הוא האופרנד הימני, מטיפוס <code>Y</code>.",
      say="והפרמטר היחיד שלה הוא האופרנד הימני, מהמחלקה וַואי.", do=show("q-ok-a"), hold=0.3),
    P("אופרטור במחלקה <code>Y</code> היה מתאים לביטוי ההפוך, <code>y + x</code>, ולא לזה.",
      say="אופרטור במחלקה וַואי היה מתאים לביטוי ההפוך, וַואי פלוס אִקְס, ולא לזה.", do=show("q-x-b")),
    P("והתשובות עם שני פרמטרים נופלות מיד: אופרטור חבר בינארי מקבל פרמטר אחד, כי השמאלי הוא <code>this</code>.",
      say="והתשובות עם שני פרמטרים נופלות מיד: אופרטור חבר בינארי מקבל פרמטר אחד, כי השמאלי הוא דִּיס.",
      do=show("q-x-c", "q-x-d")),
    P("בדקנו בקומפיילר את ארבע התשובות, ורק הראשונה עוברת קומפילציה.", do=hide("e-hl6") + show("e1-c"), hold=0.5),
], stage=f'<div class="cx-stack">{code_ex}'
         + st.card("e1-c", "rule", "🔑 <code>x + y</code> &larr; <code>x.operator+(y)</code>: חבר ב-<code>X</code>, "
                                   "פרמטר <code>Y</code>") + '</div>',
   panel=f'<div class="qstem"><span class="qid">{Q["id"]}</span>מה צריך לעשות כדי שהתכנית תעבור קומפילציה?</div>'
         + st.options("q", OPTS))

recap = Scene("recap", "סיכום", [
    P("לסיכום: אופרטור הוא פונקציה, וביטוי עם אופרטור הוא קריאה לה.", do=show("r-1", "r-r0", "r-c0")),
    P("כשהאופרטור חבר, הוא נקרא על האופרנד השמאלי, שהוא <code>this</code>.",
      say="כשהאופרטור חבר, הוא נקרא על האופרנד השמאלי, שהוא דִּיס.", do=show("r-2")),
    P("לכן לבינארי יש פרמטר אחד, האופרנד הימני, ולאונרי אין פרמטרים בכלל.", do=show("r-3", "r-r1", "r-c1")),
    P("ופלוס מחזיר ערך חדש, בעוד שפלוס שווה משנה את האובייקט ומחזיר אותו. נתראה ברמה הבאה.",
      do=show("r-4"), hold=0.6),
], stage=f'<div class="cx-stack">{ox.rewrite("r", [IDEA_ROWS[0], IDEA_ROWS[3]], size=40)}</div>',
   panel=st.card("r-1", "rule", "🔑 <code>a + b</code> היא קריאה לפונקציה")
         + st.card("r-2", "rule", "🔑 אופרטור חבר נקרא על האופרנד השמאלי")
         + st.card("r-3", "ex", "בינארי: פרמטר אחד. אונרי: אפס פרמטרים")
         + st.card("r-4", "trap", "⚠️ <code>+</code> לא משנה את <code>a</code>, <code>+=</code> כן"))

VIDEO = Video("O01", "operators", "אופרטור כפונקציה חברה", [title, idea, ex1, ex2, ex3, exam, recap],
              bank={"18A-B-Q22": "a"})
