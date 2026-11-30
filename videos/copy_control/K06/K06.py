# -*- coding: utf-8 -*-
"""K06 · העתקה בירושה ובהכלה — video script (build: tools/video/vid.py K06).

Source: courses/copy_control/C06.js (lesson + goal). Exam: an original "בסגנון מבחן" question (bank={}): a derived
class D (base B, member M) whose own operator= does not forward to the base or the member, while its copy
constructor is the compiler's; output `b m bc mc da`.
Avoided on purpose: the planned anchor 21B-A-Q10 (B without operator=, A::operator= doubles na: prints 14) is a
content twin of the level quiz C06-Q5 (the same program with +10, prints 112), so solving it would answer that quiz
item. Also avoided: the C06 quiz programs (A/B with Ad/Ac/Bc with and without `: A(o)`, W with a member M printing
m/mc, W with a user copy ctor that forgets m) and the boss items. The worked examples use new classes R (base),
T (member) and Car, which combine a base and a member in one class.
Every output below is compiled and run with clang++ (w_code.run, cached in videos/cpp_cache/).
"""
from vid import P, Scene, Video, show, hide
import stage as st
import w_code as cx
from w_code import LET as L

# ---------------------------------------------------------------- programs (verified)
RT = """struct R {
    R()                    { cout << "R "; }
    R(const R&)            { cout << "Rc "; }
    R& operator=(const R&) { cout << "Ra "; return *this; }
};
struct T {
    T()                    { cout << "T "; }
    T(const T&)            { cout << "Tc "; }
    T& operator=(const T&) { cout << "Ta "; return *this; }
};
"""
CAR1 = """struct Car : R {
    T t;
};
int main() {
    Car a;
    Car b = a;
    b = a;
}"""
SRC1 = RT + CAR1
OUT1 = cx.run(SRC1).split()
assert OUT1 == ["R", "T", "Rc", "Tc", "Ra", "Ta"]
CARX = """struct Car : R {
    T t;
    Car() {}
    Car(const Car& o) : t(o.t) { cout << "Cc "; }
};
int main() {
    Car a;
    Car b = a;
}"""
SRC2 = RT + CARX
OUT2 = cx.run(SRC2).split()
assert OUT2 == ["R", "T", "R", "Tc", "Cc"]
SRC2F = SRC2.replace(": t(o.t)", ": R(o), t(o.t)")
OUT2F = cx.run(SRC2F).split()
assert OUT2F == ["R", "T", "Rc", "Tc", "Cc"]
# without t(o.t) as well, the member is default-built too
assert cx.run(SRC2.replace(" : t(o.t)", "")).split() == ["R", "T", "R", "T", "Cc"]

# exam (original, exam style)
EX = """struct B {
    B()                    { cout << "b "; }
    B(const B&)            { cout << "bc "; }
    B& operator=(const B&) { cout << "ba "; return *this; }
};
struct M {
    M()                    { cout << "m "; }
    M(const M&)            { cout << "mc "; }
    M& operator=(const M&) { cout << "ma "; return *this; }
};
struct D : B {
    M m;
    D() {}
    D& operator=(const D& o) { cout << "da "; return *this; }
};
int main() {
    D x;
    D y = x;
    y = x;
}"""
OUTX = cx.run(EX)
assert OUTX == "b m bc mc da"
# with the compiler's operator= the base and member would be assigned
assert cx.run(EX.replace('    D& operator=(const D& o) { cout << "da "; return *this; }\n', "")) == "b m bc mc ba ma"
# a forwarding operator= would print ba ma da
assert cx.run(EX.replace('{ cout << "da "; return *this; }',
                         '{ B::operator=(o); m = o.m; cout << "da "; return *this; }')) == "b m bc mc ba ma da"
OPTS = [("a", "<code>b m bc mc da</code>"), ("b", "<code>b m bc mc ba ma da</code>"),
        ("c", "<code>b m b m da</code>"), ("d", "<code>b m bc mc da ba ma</code>")]
assert OPTS[0][1] == f"<code>{OUTX}</code>"

# ---------------------------------------------------------------- stage pieces
code1 = cx.code("a", SRC1, tags={15: "ctor", 16: "copy", 17: "assign"}, size=23)
out1 = cx.outstrip("ao", OUT1)
code2 = cx.code("b", SRC2, tags={14: ("בלי R(o)", "bad"), 18: "copy"}, size=23)
out2 = cx.outstrip("bo", OUT2)
out2f = cx.outstrip("ko", OUT2F, label="עם R(o)")
code_ex = cx.code("e", EX, tags={14: ("לא מעבירה הלאה", "bad"), 18: ("אוטומטי", "copy"), 19: ("שלנו", "assign")},
                  size=21)

R_, T_ = L["r"], L["t"]
CAR = "קָאר"


def toks(*s):
    return ", ".join(s)


# ---------------------------------------------------------------- scenes
title = Scene("title", "", [
    P("בסרטון הזה נראה מה קורה כשמעתיקים אובייקט שיש לו מחלקת בסיס, או שדות שהם אובייקטים."),
    P("נראה מה הקומפיילר עושה בשבילנו, ומה נשכח כשכותבים העתקה בעצמנו."),
    P("ובסוף נפתור שאלה בסגנון מבחן על השמה בירושה.", hold=0.4),
], stage='<div class="kicker">K06 · בנאי העתקה והשמה</div><h1>העתקה בירושה ובהכלה</h1>'
         '<p>לעקוב אחרי מה נקרא כשמעתיקים אובייקט עם בסיס או עם שדות אובייקט.</p>', layout="title")

idea = Scene("idea", "הרעיון", [
    P("אובייקט של מחלקה נגזרת בנוי מחלקים: חלק הבסיס, ואחריו כל השדות שלו."),
    P("כשמעתיקים את האובייקט, צריך להעתיק כל חלק, וכל חלק יודע להעתיק את עצמו.", do=show("i-1")),
    P("בנאי ההעתקה האוטומטי קורא לבנאי ההעתקה של הבסיס, ואז לבנאי ההעתקה של כל שדה.", do=show("i-2")),
    P("וההשמה האוטומטית קוראת להשמה של הבסיס, ואז להשמה של כל שדה.", do=show("i-3"), hold=0.3),
    P("אבל אם כתבתם העתקה בעצמכם, היא עושה רק מה שכתבתם. מה שלא העברתם הלאה, לא מועתק.",
      do=show("i-r1"), hold=0.4),
], stage='<div class="cx-stack">' + st.card("i-1", "ex", "אובייקט נגזר = <b>חלק הבסיס</b> + <b>השדות</b>")
         + st.card("i-2", "ex", "בנאי העתקה אוטומטי: בנאי העתקה של הבסיס, ואז של כל שדה")
         + st.card("i-3", "ex", "השמה אוטומטית: השמה של הבסיס, ואז של כל שדה") + '</div>',
   panel=st.card("i-r1", "trap", "⚠️ העתקה שכתבתם בעצמכם: רק מה שכתבתם"))

ex1 = Scene("ex1", "העתקה אוטומטית", [
    P("מחלקת בסיס <code>R</code> ומחלקה <code>T</code>. כל פעולה שלהן מדפיסה את האות, ועוד סִי להעתקה או אֵיי להשמה.",
      say=f"מחלקת בסיס {R_} ומחלקה {T_}. כל פעולה שלהן מדפיסה את האות, ועוד סִי להעתקה, או אֵיי להשמה.",
      do=show("a", "ao")),
    P("<code>Car</code> יורשת מ-<code>R</code>, ויש לה שדה <code>t</code> מטיפוס <code>T</code>. אין לה שום פעולה משלה.",
      say=f"{CAR} יורשת מ{R_}, ויש לה שדה {T_} מטיפוס {T_}. אין לה שום פעולה משלה.",
      do=show("a-hl11", "a-hl12")),
    P("<code>Car a;</code> קודם הבסיס, ואז השדה: <code>R</code>, ואחריו <code>T</code>.",
      say=f"{CAR} {L['a']}: קודם הבסיס, ואז השדה. {R_}, ואחריו {T_}.",
      do=hide("a-hl11", "a-hl12") + show("a-hl15", "a-t15", "ao-o0", "ao-o1")),
    P("<code>Car b = a;</code> בנאי ההעתקה האוטומטי מעתיק את הבסיס, ואז את השדה.",
      say=f"{CAR} {L['b']} שווה {L['a']}: בנאי ההעתקה האוטומטי מעתיק את הבסיס, ואז את השדה.",
      do=hide("a-hl15") + show("a-hl16", "a-t16")),
    P("ולכן מודפס <code>Rc</code> ואחריו <code>Tc</code>.", say=f"ולכן מודפס {toks(R_ + ' סִי', T_ + ' סִי')}.",
      do=show("ao-o2", "ao-o3")),
    P("<code>b = a;</code> וההשמה האוטומטית קוראת להשמה של הבסיס ושל השדה: <code>Ra</code>, <code>Ta</code>.",
      say=f"{L['b']} שווה {L['a']}: וההשמה האוטומטית קוראת להשמה של הבסיס ושל השדה. {R_} אֵיי, {T_} אֵיי.",
      do=hide("a-hl16") + show("a-hl17", "a-t17", "ao-o4", "ao-o5"), hold=0.3),
    P("כשלא כותבים כלום, כל חלק מועתק בפעולה שלו. בדיוק מה שרצינו.", do=hide("a-hl17") + show("a1-c"), hold=0.4),
], stage=f'<div class="cx-stack">{code1}{out1}</div>',
   panel=st.card("a1-c", "rule", "🔑 העתקה אוטומטית: הבסיס, ואז השדות, כל אחד בפעולה שלו"))

ex2 = Scene("ex2", "בנאי העתקה שכותבים", [
    P("עכשיו <code>Car</code> כותבת בנאי העתקה משלה. ברשימת האתחול שלו יש רק את השדה <code>t</code>.",
      say=f"עכשיו {CAR} כותבת בנאי העתקה משלה. ברשימת האתחול שלו יש רק את השדה {T_}.",
      do=show("b", "bo", "b-hl14")),
    P("<code>Car a;</code> מדפיס <code>R</code> ו-<code>T</code>, כמו קודם.",
      say=f"{CAR} {L['a']} מדפיס {R_} ו{T_}, כמו קודם.", do=show("bo-o0", "bo-o1")),
    P("<code>Car b = a;</code> נכנסת לבנאי שכתבנו. מה עם חלק הבסיס?",
      say=f"{CAR} {L['b']} שווה {L['a']} נכנסת לבנאי שכתבנו. מה עם חלק הבסיס?", do=show("b-hl18", "b-t18")),
    P("הוא לא מופיע ברשימת האתחול, ולכן הוא נבנה בבנאי ברירת המחדל: <code>R</code>, ולא <code>Rc</code>.",
      say=f"הוא לא מופיע ברשימת האתחול, ולכן הוא נבנה בבנאי ברירת המחדל: {R_}, ולא {R_} סִי.",
      do=show("b-t14", "bo-o2")),
    P("השדה כן מופיע, ולכן הוא מועתק: <code>Tc</code>. ורק בסוף רץ הגוף: <code>Cc</code>.",
      say=f"השדה כן מופיע, ולכן הוא מועתק: {T_} סִי. ורק בסוף רץ גוף הבנאי, סִי סִי.",
      do=show("bo-o3", "bo-o4"), hold=0.3),
    P("התיקון: מוסיפים את הבסיס לרשימת האתחול, עם האובייקט <code>o</code>. ואז מודפס <code>Rc</code>.",
      say=f"התיקון: מוסיפים את הבסיס לרשימת האתחול, עם האובייקט {L['o']}. ואז מודפס {R_} סִי.",
      do=hide("b-hl18") + show("ko", "ko-o0", "ko-o1", "ko-o2", "ko-o3", "ko-o4", "b1-c")),
    P("זה עובד כי <code>o</code> הוא גם <code>R</code>: מחלקה נגזרת היא סוג של מחלקת הבסיס.",
      say=f"זה עובד כי {L['o']} הוא גם {R_}: מחלקה נגזרת היא סוג של מחלקת הבסיס.", hold=0.4),
], stage=f'<div class="cx-stack">{code2}</div>',
   panel=f'<div class="cx-stack">{out2}{out2f}</div>'
         + st.card("b1-c", "rule", "🔑 <code>Car(const Car&amp; o) : R(o), t(o.t)</code>"))

exam = Scene("exam", "שאלה בסגנון מבחן", [
    P("שאלה בסגנון מבחן: מה מדפיסה התכנית?", do=show("e")),
    P("ל-<code>D</code> יש בסיס <code>B</code> ושדה <code>m</code>. היא כותבת אופרטור השמה משלה, אבל לא בנאי העתקה.",
      say=f"ל{L['d']} יש בסיס {L['b']} ושדה {L['m']}. היא כותבת אופרטור השמה משלה, אבל לא בנאי העתקה.",
      do=show("e-hl11", "e-hl12", "e-hl14")),
    P("<code>D x;</code> בסיס ואז שדה: <code>b m</code>.",
      say=f"{L['d']} {L['x']}: בסיס ואז שדה, {L['b']} ו{L['m']}.", do=hide("e-hl11", "e-hl12", "e-hl14") + show("e-hl17")),
    P("<code>D y = x;</code> בנאי ההעתקה הוא האוטומטי, ולכן הוא מעתיק את הבסיס ואת השדה: <code>bc mc</code>.",
      say=f"{L['d']} {L['y']} שווה {L['x']}: בנאי ההעתקה הוא האוטומטי, ולכן הוא מעתיק את הבסיס ואת השדה.",
      do=hide("e-hl17") + show("e-hl18", "e-t18")),
    P("<code>y = x;</code> כאן נקראת ההשמה שכתבנו. והיא רק מדפיסה <code>da</code>.",
      say=f"{L['y']} שווה {L['x']}: כאן נקראת ההשמה שכתבנו, והיא רק מדפיסה דִּי אֵיי.",
      do=hide("e-hl18") + show("e-hl19", "e-t19", "e-hl14")),
    P("היא לא קוראת להשמה של הבסיס, ולא להשמה של השדה. הקומפיילר לא מוסיף אותן בשבילה.",
      do=show("e-t14", "e1-c"), hold=0.3),
    P("לכן הפלט הוא רק חמש המילים האלה, ואין בו את ההשמות של הבסיס והשדה.", do=hide("e-hl19", "e-hl14") + show("q-ok-a")),
    P("התשובה עם שתי ההשמות הנוספות היא מה שהיה קורה אילו ההשמה הייתה קוראת להן במפורש.",
      do=show("q-x-b", "q-x-d")),
    P("והתשובה עם בנאים רגילים מתאימה לבנאי העתקה שכתבנו בלי רשימת אתחול. כאן הוא אוטומטי.",
      do=show("q-x-c"), hold=0.5),
], stage=f'<div class="cx-stack">{code_ex}</div>',
   panel='<div class="qstem"><span class="qid">בסגנון מבחן</span>מה מדפיסה התכנית?</div>'
         + st.options("q", OPTS)
         + st.card("e1-c", "trap", "⚠️ השמה שכתבתם לא קוראת לבד להשמה של הבסיס והשדות"))

recap = Scene("recap", "סיכום", [
    P("לסיכום: העתקה אוטומטית מעתיקה את הבסיס ואז את השדות, כל אחד בפעולה שלו.", do=show("r-1")),
    P("בנאי העתקה שכתבתם בונה כברירת מחדל כל חלק שלא הופיע ברשימת האתחול.", do=show("r-2")),
    P("והשמה שכתבתם לא קוראת להשמה של הבסיס והשדות, אלא אם קראתם להן בעצמכם.", do=show("r-3")),
    P("בפעם הבאה: מבחן הגמר של הקורס. נתראה שם.", do=show("r-4"), hold=0.6),
], stage='<div class="cx-stack"><h1>העתקה בירושה ובהכלה</h1></div>',
   panel=st.card("r-1", "rule", "🔑 אוטומטי: בסיס, ואז שדות")
         + st.card("r-2", "trap", "⚠️ בנאי העתקה ידני: מה שלא ברשימת האתחול נבנה כברירת מחדל")
         + st.card("r-3", "trap", "⚠️ השמה ידנית: רק מה שכתבתם")
         + st.card("r-4", "ex", "<code>: R(o), t(o.t)</code> מעביר את ההעתקה הלאה"))

VIDEO = Video("K06", "copy_control", "העתקה בירושה ובהכלה", [title, idea, ex1, ex2, exam, recap], bank={})
