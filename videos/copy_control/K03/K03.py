# -*- coding: utf-8 -*-
"""K03 · החתימות הנכונות — video script (build: tools/video/vid.py K03).

Source: courses/copy_control/C03.js (lesson + goal). Exam anchor: 24B-A-Q15 (class Box with `Box(Box b)`: the program
does not compile), which no guided quiz uses.
Avoided on purpose: the five C03 quiz items (the four X(...) constructors, `const T a; T b = a;` with T(T&), the
`void operator=` chain, `(a = N(8)).v = 9`, an operator= that returns T by value) and the boss items 23S-A-Q2 (three
Point constructors) and 19A-A-Q21 (four operator= declarations): no list of signatures is judged on screen. The
const example uses a new function `keep(const T&)`, the chain example a new class W whose operator= prints who is
assigned from whom.
Every output and compile verdict below comes from clang++ (w_code.run / compiles, cached in videos/cpp_cache/).
"""
from vid import P, Scene, Video, show, hide, BANK
import re
import stage as st
import w_code as cx
from w_code import LET as L

# ---------------------------------------------------------------- programs (verified)
SIG = """struct T {
    T(const T& o);
    T& operator=(const T& o);
};"""

# ex1: why const. A T(T&) constructor cannot copy from a const reference
CONST_NC = """struct T {
    T() {}
    T(T& o) {}
};
void keep(const T& r) {
    T mine = r;
}"""
CONST_OK = CONST_NC.replace("T(T& o)", "T(const T& o)")
assert not cx.compiles(CONST_NC + "\nint main() {}")
assert cx.compiles(CONST_OK + "\nint main() {}")
assert any("no matching constructor" in e or "binds" in e or "drops" in e for e in cx.errors(CONST_NC + "\nint main() {}"))

# ex2: operator= returns T& and *this, so a = b = c works right to left
W_SRC = """struct W {
    char id;
    int v;
    W(char i, int x) : id(i), v(x) {}
    W& operator=(const W& o) {
        cout << id << "=" << o.id << " ";
        v = o.v;
        return *this;
    }
};
int main() {
    W a('a', 1), b('b', 2), c('c', 3);
    a = b = c;
    cout << a.v;
}"""
OUT2 = cx.run(W_SRC).split()
assert OUT2 == ["b=c", "a=b", "3"]
# the result of b = c is b itself (a reference to the left object)
assert cx.run(W_SRC.replace("    a = b = c;\n    cout << a.v;", "    cout << (&(b = c) == &b);")) == "b=c 1"

# exam 24B-A-Q15
Q = BANK["24B-A-Q15"]
EX = re.search(r"```cpp\n(.*?)\n```", Q["question"], re.S).group(1).replace("\t", "    ")
assert Q["correctId"] == "d"
assert not cx.compiles(EX)
ERR = cx.errors(EX)
assert any("copy constructor must pass its first argument by reference" in e for e in ERR), ERR
# the distractor: with a legal copy constructor the program would print 3.3 then 4.3
FIXED = EX.replace("Box(Box b)", "Box(const Box& b)")
assert cx.run(FIXED) == "3.34.3"
OPTS = [(o["id"], o["value"] if o["id"] == "d" else f"<code>{o['value']}</code>") for o in Q["options"]]
assert [o["value"] for o in Q["options"]][0] == "3.34.3"
EXL = EX.split("\n")
LB = next(i for i, l in enumerate(EXL, 1) if "Box(Box b)" in l)
LMAIN = next(i for i, l in enumerate(EXL, 1) if "Box b2 = b1;" in l)

# ---------------------------------------------------------------- stage pieces
code_sig = cx.code("i", SIG, tags={2: "copy", 3: "assign"}, numbers=False, size=38)
code_nc = cx.code("a", CONST_NC, tags={3: ("בלי const", "bad"), 6: ("לא מתקמפל", "bad")}, size=26)
code_ok = cx.code("k", CONST_OK, tags={3: ("עם const", "ok"), 6: ("מתקמפל", "ok")}, size=26)
code_w = cx.code("b", W_SRC, tags={5: ("מחזירה הפניה", "assign"), 8: ("האובייקט עצמו", "assign"),
                                    13: ("מימין לשמאל", "assign")}, size=25)
out_w = cx.outstrip("bo", OUT2)
code_ex = cx.code("e", "\n".join(EXL), tags={LB: ("לפי ערך!", "bad"), LMAIN: "copy"}, size=21)

T = L["t"]
OPEQ = "אופרטור שווה"


# ---------------------------------------------------------------- scenes
title = Scene("title", "", [
    P("בסרטון הזה נלמד את החתימות הנכונות של בנאי העתקה ושל אופרטור השמה."),
    P("ולא רק לשנן אותן: נבין למה כל חלק בחתימה נמצא שם."),
    P("ובסוף נפתור שאלה ממבחן שבה חתימה אחת שגויה מפילה את כל התכנית.", hold=0.4),
], stage='<div class="kicker">K03 · בנאי העתקה והשמה</div><h1>החתימות הנכונות</h1>'
         '<p>לזהות בנאי העתקה ואופרטור השמה בחתימה תקינה, ולהסביר כל חלק בה.</p>', layout="title")

idea = Scene("idea", "הרעיון", [
    P("אלה שתי החתימות המקובלות, למחלקה בשם <code>T</code>.", say=f"אלה שתי החתימות המקובלות, למחלקה בשם {T}.",
      do=show("i")),
    P("בנאי ההעתקה מקבל <code>const T&amp;</code>: הפניה קבועה לאובייקט שממנו מעתיקים.",
      say=f"בנאי ההעתקה מקבל הפניה קבועה ל{T}, כלומר לאובייקט שממנו מעתיקים.", do=show("i-hl2", "i-t2")),
    P("למה הפניה? כי כדי להעביר פרמטר לפי ערך, צריך ליצור ממנו עותק.", do=show("i-q")),
    P("ועותק נוצר בבנאי ההעתקה. כלומר, בנאי העתקה שמקבל לפי ערך היה צריך לקרוא לעצמו, ושוב, בלי סוף.",
      do=show("i-r1")),
    P("לכן הקומפיילר פשוט דוחה בנאי כזה. נראה את זה בשאלת המבחן.", hold=0.3),
    P("ואופרטור ההשמה מקבל את אותה הפניה קבועה, ומחזיר <code>T&amp;</code>, הפניה לאובייקט שבצד שמאל.",
      say=f"ואופרטור ההשמה מקבל את אותה הפניה קבועה, ומחזיר הפניה ל{T}, כלומר לאובייקט שבצד שמאל.",
      do=hide("i-hl2") + show("i-hl3", "i-t3")),
    P("את ה-<code>const</code> ואת ההחזרה נבין עכשיו, כל אחד בדוגמה משלו.",
      say="את המילה קוֹנְסְט ואת ההחזרה נבין עכשיו, כל אחד בדוגמה משלו.", do=hide("i-hl3"), hold=0.4),
], stage=f'<div class="cx-stack">{code_sig}</div>',
   panel=st.card("i-q", "ex", "פרמטר לפי ערך = עותק = קריאה לבנאי ההעתקה")
         + st.card("i-r1", "rule", "🔑 בנאי העתקה מקבל <b>הפניה</b>. לפי ערך הוא היה קורא לעצמו בלי סוף"))

ex1 = Scene("ex1", "למה const", [
    P("למה <code>const</code>? הנה מחלקה <code>T</code> שבנאי ההעתקה שלה מקבל <code>T&amp;</code> בלי <code>const</code>.",
      say=f"למה קוֹנְסְט? הנה מחלקה {T}, שבנאי ההעתקה שלה מקבל הפניה בלי קוֹנְסְט.", do=show("a", "a-hl3", "a-t3")),
    P("הפונקציה <code>keep</code> מקבלת הפניה קבועה <code>r</code>, ומנסה לבנות ממנה עותק בשם <code>mine</code>.",
      say=f"הפונקציה קִיפּ מקבלת הפניה קבועה בשם {L['r']}, ומנסה לבנות ממנה עותק בשם מַיין.",
      do=hide("a-hl3") + show("a-hl6")),
    P("אבל דרך הפניה קבועה מותר רק לקרוא, והבנאי מבקש הפניה שמותר לשנות דרכה. הקומפיילר מסרב.",
      do=show("a-t6"), hold=0.3),
    P("מוסיפים <code>const</code> לפרמטר של בנאי ההעתקה, ואותה פונקציה מתקמפלת.",
      say="מוסיפים קוֹנְסְט לפרמטר של בנאי ההעתקה, ואותה פונקציה מתקמפלת.",
      do=hide("a-hl6") + show("k", "k-hl3", "k-t3", "k-t6")),
    P("ה-<code>const</code> הוא הבטחה: בנאי ההעתקה רק קורא מהמקור, ולא משנה אותו.",
      say="הקוֹנְסְט הוא הבטחה: בנאי ההעתקה רק קורא מהמקור, ולא משנה אותו.", do=hide("k-hl3") + show("a1-c")),
    P("וההבטחה הזאת מאפשרת להעתיק גם אובייקט קבוע, וגם אובייקט שהגיע דרך הפניה קבועה.", do=show("a2-c"),
      hold=0.4),
], stage=f'<div class="cx-row">{code_nc}{code_ok}</div>',
   panel=st.card("a1-c", "rule", "🔑 <code>const T&amp;</code>: המקור רק נקרא, לא משתנה")
         + st.card("a2-c", "ex", "בלי <code>const</code> אי אפשר להעתיק ממקור קבוע"))

ex2 = Scene("ex2", "שרשרת השמות", [
    P("ועכשיו ההחזרה. המחלקה <code>W</code> מחזיקה שם של אות, וערך.",
      say=f"ועכשיו ההחזרה. המחלקה {L['w']} מחזיקה שם של אות, וערך.", do=show("b", "bo")),
    P("אופרטור ההשמה שלה מדפיס מי מקבל ממי, מעתיק את הערך, ומחזיר <code>*this</code>.",
      say="אופרטור ההשמה שלה מדפיס מי מקבל ממי, מעתיק את הערך, ומחזיר את האובייקט עצמו, כוכבית דִיס.",
      do=show("b-hl5", "b-hl8", "b-t5", "b-t8")),
    P("נעקוב אחרי השורה <code>a = b = c;</code>",
      say=f"נעקוב אחרי השורה {L['a']} שווה {L['b']} שווה {L['c']}.", do=hide("b-hl5", "b-hl8") + show("b-hl13")),
    P("השמה מתבצעת מימין לשמאל. קודם <code>b = c</code>, ומודפס <code>b=c</code>.",
      say=f"השמה מתבצעת מימין לשמאל. קודם {L['b']} שווה {L['c']}, וזה מה שמודפס.",
      do=show("b-t13", "bo-o0")),
    P("התוצאה של הביטוי הזה היא מה שהאופרטור החזיר: הפניה ל-<code>b</code> עצמו.",
      say=f"התוצאה של הביטוי הזה היא מה שהאופרטור החזיר: הפניה ל{L['b']} עצמו.", do=show("b1-c")),
    P("ואותו <code>b</code> הופך לצד הימני של ההשמה הבאה: <code>a = b</code>.",
      say=f"ואותו {L['b']} הופך לצד הימני של ההשמה הבאה, {L['a']} שווה {L['b']}.", do=show("bo-o1")),
    P("לכן בסוף הערך של <code>a</code> הוא שלוש, הערך שהתחיל ב-<code>c</code>.",
      say=f"לכן בסוף הערך של {L['a']} הוא שלוש, הערך שהתחיל ב{L['c']}.", do=hide("b-hl13") + show("bo-o2"),
      hold=0.3),
    P("ההחזרה בהפניה היא שמאפשרת לשרשר השמות, בדיוק כמו עם משתנים מטיפוס <code>int</code>.",
      say="ההחזרה בהפניה היא שמאפשרת לשרשר השמות, בדיוק כמו עם משתנים מטיפוס אִינְט.", do=show("b2-c"), hold=0.4),
], stage=f'<div class="cx-stack">{code_w}{out_w}</div>',
   panel=st.card("b1-c", "ex", "<code>b = c</code> מחזירה הפניה ל-<code>b</code> עצמו")
         + st.card("b2-c", "rule", "🔑 <code>T&amp; operator=</code> עם <code>return *this;</code> מאפשר <code>a = b = c</code>"))

exam = Scene("exam", "שאלה ממבחן", [
    P("שאלה ממבחן: מה מדפיסה התכנית?", do=show("e")),
    P("לפני שמחשבים הדפסות, בודקים את החתימות. יש כאן בנאי עם שלושה מספרים, ובנאי שמקבל <code>Box</code>.",
      say="לפני שמחשבים הדפסות, בודקים את החתימות. יש כאן בנאי עם שלושה מספרים, ובנאי שמקבל בּוֹקְס.",
      do=show(f"e-hl{LB}")),
    P("הבנאי השני מקבל <code>Box</code> לפי ערך, בלי אמפרסנד. זה אמור להיות בנאי ההעתקה.",
      say="הבנאי השני מקבל בּוֹקְס לפי ערך, בלי אמפרסנד. זה אמור להיות בנאי ההעתקה.", do=show(f"e-t{LB}")),
    P("וכמו שראינו, כדי להעביר את הפרמטר לפי ערך, צריך כבר בנאי העתקה. הוא היה קורא לעצמו בלי סוף.",
      do=show("e1-c")),
    P("לכן הקומפיילר דוחה את הבנאי הזה, והתכנית כולה לא עוברת קומפילציה.", do=show("q-ok-d"), hold=0.3),
    P("המלכודת היא להתחיל לחשב את ההדפסות של <code>height</code>.",
      say="המלכודת היא להתחיל לחשב את ההדפסות של הגובה.", do=hide(f"e-hl{LB}") + show("e2-c")),
    P("עם חתימה תקינה היה מודפס שלוש נקודה שלוש, ואחריו ארבע נקודה שלוש. זו אחת התשובות, אבל התכנית לא מגיעה לשם.",
      do=show("q-x-a")),
    P("ושתי התשובות האחרות טועות גם בחישוב של הקידום המאוחר.", do=show("q-x-b", "q-x-c")),
    P("אז קודם כל בודקים חתימות. רק אם הכול מתקמפל, מחשבים פלט.", hold=0.5),
], stage=f'<div class="cx-stack">{code_ex}</div>',
   panel=f'<div class="qstem"><span class="qid">{Q["id"]}</span>מה מדפיסה התכנית הבאה?</div>'
         + st.options("q", OPTS)
         + st.card("e1-c", "trap", "⚠️ <code>Box(Box b)</code> לא מתקמפל")
         + st.card("e2-c", "ex", "קודם קומפילציה, אחר כך פלט"))

recap = Scene("recap", "סיכום", [
    P("לסיכום: בנאי העתקה מקבל הפניה קבועה. הפניה, כי לפי ערך הוא היה קורא לעצמו בלי סוף.",
      do=show("r-1", "r-hl2", "r-t2")),
    P("וקבועה, כדי שאפשר יהיה להעתיק גם ממקור קבוע.", do=show("r-2")),
    P("אופרטור השמה מקבל את אותה הפניה קבועה, ומחזיר הפניה לאובייקט עצמו.",
      do=hide("r-hl2") + show("r-hl3", "r-t3", "r-3")),
    P("וכך אפשר לשרשר השמות מימין לשמאל. נתראה ברמה הבאה.", do=show("r-4"), hold=0.6),
], stage=f'<div class="cx-stack">{cx.code("r", SIG, tags={2: "copy", 3: "assign"}, numbers=False, size=38)}</div>',
   panel=st.card("r-1", "rule", "🔑 <code>T(const T&amp;)</code>: הפניה, אחרת רקורסיה בלי סוף")
         + st.card("r-2", "rule", "🔑 <code>const</code>: אפשר להעתיק גם ממקור קבוע")
         + st.card("r-3", "rule", "🔑 <code>T&amp; operator=(const T&amp;)</code> עם <code>return *this;</code>")
         + st.card("r-4", "ex", "<code>a = b = c</code>: קודם <code>b = c</code>, ואז <code>a = b</code>"))

VIDEO = Video("K03", "copy_control", "החתימות הנכונות", [title, idea, ex1, ex2, exam, recap], bank={"24B-A-Q15": "d"})
