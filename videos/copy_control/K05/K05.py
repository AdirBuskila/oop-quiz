# -*- coding: utf-8 -*-
"""K05 · העתקה עמוקה וחוק השלושה — video script (build: tools/video/vid.py K05).

Source: courses/copy_control/C05.js (lesson + goal). Exam: an original "בסגנון מבחן" question (bank={}): a class
with a deep copy constructor whose operator= forgets `delete p;`, and a `live` counter of blocks not yet freed;
the program prints 1 (the old block of `a` leaks).
Avoided on purpose: the planned anchor 21B-B-Q1 ("what must be added: copy ctor + operator=") is a content twin of
the level quiz C05-Q3 (same question about the X class, same answer) and of 20B-A-Q2, so solving it would answer
that quiz item. Also avoided: the six C05 quiz programs (Deep a(5) / b = a / *b.p = 9; a = b / *b.p = 7; the
self-assignment-without-check question; the allocs counter over a(1), b = a, c(2), c = a; the a = b = c chain),
and the boss items. What goes wrong without the `this != &o` check (C05-Q4) is not explained on screen; the check is
only shown to skip `b = b;`. The trace uses a new main (a(4), b(7), b = a, b = b) that prints +v / -v for every
allocation and free.
Every output below is compiled and run with clang++ (w_code.run, cached in videos/cpp_cache/).
"""
from vid import P, Scene, Video, show, hide
import stage as st
import w_code as cx
from w_code import LET as L

# ---------------------------------------------------------------- programs (verified)
DEEP = """struct Deep {
    int* p;
    Deep(int v) : p(new int(v)) { cout << "+" << v << " "; }
    Deep(const Deep& o) : p(new int(*o.p)) { cout << "+" << *p << " "; }
    Deep& operator=(const Deep& o) {
        if (this != &o) {
            cout << "-" << *p << " ";  delete p;
            p = new int(*o.p);  cout << "+" << *p << " ";
        }
        return *this;
    }
    ~Deep() { cout << "-" << *p << " ";  delete p; }
};
"""
MAIN1 = """int main() {
    Deep a(4);
    Deep b(7);
    b = a;
    b = b;
}"""
SRC1 = DEEP + MAIN1
OUT1 = cx.run(SRC1).split()
assert OUT1 == ["+4", "+7", "-7", "+4", "-4", "-4"]
assert sum(t[0] == "+" for t in OUT1) == sum(t[0] == "-" for t in OUT1) == 3      # every block freed exactly once
BODY1 = MAIN1.split("\n")[1:-1]
PART = [cx.run(DEEP + "int main() {\n" + "\n".join(BODY1[:k]) + "\n    cout << \"| \";\n}").split() for k in (1, 2, 3, 4)]
assert [p[:p.index("|")] for p in PART] == [OUT1[:1], OUT1[:2], OUT1[:4], OUT1[:4]]   # b = b prints nothing
# after b = a the two blocks are independent
assert cx.run(DEEP + "int main() {\n    Deep a(4);\n    Deep b(7);\n    b = a;\n    *b.p = 9;\n"
              "    cout << \"| \" << *a.p << \" | \";\n}").split() == ["+4", "+7", "-7", "+4", "|", "4", "|", "-9", "-4"]
# and the copy constructor allocates a block of its own
assert cx.run(DEEP + "int main() {\n    Deep a(4);\n    Deep c(a);\n    cout << (a.p != c.p) << \" \";\n}").split() \
    == ["+4", "+4", "1", "-4", "-4"]
DL = DEEP.split("\n")
ln = lambda s: next(i for i, l in enumerate(DL, 1) if s in l)
L_CC, L_OP, L_IF, L_DEL, L_NEW, L_RET, L_DT = (ln("Deep(const Deep& o)"), ln("operator="), ln("if (this"),
                                                ln(";  delete p;"), ln("p = new"), ln("return *this"), ln("~Deep"))
L_A, L_B, L_BA, L_BB = 15, 16, 17, 18
assert (SRC1.split("\n")[L_BA - 1].strip(), SRC1.split("\n")[L_BB - 1].strip()) == ("b = a;", "b = b;")

# exam (original, exam style): operator= forgets to free the old block
EX = """struct Buf {
    static int live;
    int* p;
    Buf(int v) : p(new int(v)) { live++; }
    Buf(const Buf& o) : p(new int(*o.p)) { live++; }
    Buf& operator=(const Buf& o) {
        if (this != &o) { p = new int(*o.p); live++; }
        return *this;
    }
    ~Buf() { delete p; live--; }
};
int Buf::live = 0;
int main() {
    {
        Buf a(1), b(2);
        a = b;
    }
    cout << Buf::live;
}"""
assert cx.run(EX) == "1"
FIX = EX.replace("{ p = new int(*o.p); live++; }", "{ delete p; live--; p = new int(*o.p); live++; }")
assert cx.run(FIX) == "0"
# no double free: after a = b the blocks are independent
assert cx.run(EX.replace("        a = b;\n", "        a = b;\n        *b.p = 5;\n        cout << *a.p << \" \";\n")) == "2 1"
# allocations: 3 (a, b, the assignment); frees: 2 (the two destructors)
OPTS = [("a", "0"), ("b", "1"), ("c", "2"), ("d", "3")]
ANS = "b"
assert dict(OPTS)[ANS] == cx.run(EX)
EXL = EX.split("\n")
E_OP, E_IF, E_DT, E_AS, E_OUT = (next(i for i, l in enumerate(EXL, 1) if s in l)
                                 for s in ("operator=", "if (this", "~Buf", "a = b;", "cout <<"))
E_END = E_AS + 1                                     # the closing brace of the inner block
assert EXL[E_END - 1] == "    }" and EXL[14].strip() == "Buf a(1), b(2);"

# ---------------------------------------------------------------- stage pieces
code1 = cx.code("a", SRC1, tags={L_CC: ("בלוק חדש", "copy"), L_IF: ("1", "assign"), L_DEL: ("2", "assign"),
                                 L_NEW: ("3", "assign"), L_RET: ("4", "assign"), L_DT: "dtor"}, size=21)
out1 = cx.outstrip("ao", OUT1)
code_ex = cx.code("e", EX, tags={E_IF: ("איפה delete?", "bad"), E_AS: "assign", E_END: ("2 הורסים", "dtor")},
                  size=24)

PLUS, MINUS = "פלוס", "מינוס"


# ---------------------------------------------------------------- scenes
title = Scene("title", "", [
    P("ברמה הקודמת ראינו שהעתקה רדודה של מצביע גורמת לבלוק משותף, ולשחרור כפול."),
    P("בסרטון הזה נכתוב את התיקון: העתקה עמוקה, וחוק השלושה."),
    P("ובסוף נפתור שאלה בסגנון מבחן, על השמה שכמעט נכונה.", hold=0.4),
], stage='<div class="kicker">K05 · בנאי העתקה והשמה</div><h1>העתקה עמוקה וחוק השלושה</h1>'
         '<p>לכתוב ולעקוב אחרי הורס, בנאי העתקה והשמה למחלקה עם מצביע.</p>', layout="title")

idea = Scene("idea", "חוק השלושה", [
    P("מחלקה שמקצה בלוק בבנאי צריכה לשחרר אותו בהורס. אחרת הבלוק אובד.", do=show("i-1")),
    P("אבל ברגע שיש הורס כזה, כל אובייקט חייב להחזיק בלוק משלו. אחרת שני הורסים ישחררו אותו בלוק.",
      do=show("i-2")),
    P("יש שתי דרכים להעתיק אובייקט: בנאי העתקה, כשהאובייקט נוצר, ואופרטור השמה, כשהוא כבר קיים.",
      do=show("i-3")),
    P("ושתיהן צריכות להקצות בלוק חדש ולהעתיק אליו את התוכן. זו העתקה עמוקה.", do=show("i-4"), hold=0.3),
    P("ומכאן חוק השלושה: הורס, בנאי העתקה ואופרטור השמה. אם צריך אחד מהם, צריך את שלושתם.",
      do=show("i-r1"), hold=0.4),
], stage='<div class="cx-stack">' + st.card("i-1", "ex", "בנאי עם <code>new</code> ⟵ הורס עם <code>delete</code>")
         + st.card("i-2", "ex", "הורס עם <code>delete</code> ⟵ לכל אובייקט בלוק משלו")
         + st.card("i-3", "ex", "<code>T b = a;</code> בנאי העתקה &nbsp; <code>b = a;</code> השמה")
         + st.card("i-4", "ex", "שתיהן: בלוק חדש + העתקת התוכן") + '</div>',
   panel=st.card("i-r1", "rule", "🔑 <b>חוק השלושה:</b> הורס, בנאי העתקה, אופרטור השמה. כולם או אף אחד"))

code_scene = Scene("code", "שלוש הפעולות", [
    P("הנה המחלקה <code>Deep</code>. כל הקצאה מדפיסה פלוס והערך, וכל שחרור מדפיס מינוס והערך.",
      say=f"הנה המחלקה דִיפּ. כל הקצאה מדפיסה {PLUS} והערך, וכל שחרור מדפיס {MINUS} והערך.", do=show("a", "ao")),
    P("בנאי ההעתקה מקצה בלוק חדש ומעתיק אליו את הערך שבבלוק של המקור. אין מה לשחרר: האובייקט חדש.",
      do=show(f"a-hl{L_CC}", f"a-t{L_CC}", "c1-c")),
    P("אופרטור ההשמה עובד על אובייקט שכבר מחזיק בלוק. לכן יש בו ארבעה צעדים.",
      do=hide(f"a-hl{L_CC}") + show(f"a-hl{L_OP}")),
    P("אחד: בודקים שזו לא השמה עצמית, כלומר שהמקור הוא לא האובייקט עצמו.",
      do=hide(f"a-hl{L_OP}") + show(f"a-hl{L_IF}", f"a-t{L_IF}")),
    P("שתיים: משחררים את הבלוק הישן. שלוש: מקצים בלוק חדש ומעתיקים אליו את התוכן.",
      do=hide(f"a-hl{L_IF}") + show(f"a-hl{L_DEL}", f"a-t{L_DEL}", f"a-hl{L_NEW}", f"a-t{L_NEW}")),
    P("וארבע: מחזירים את האובייקט עצמו, כמו שלמדנו ברמת החתימות.",
      do=hide(f"a-hl{L_DEL}", f"a-hl{L_NEW}") + show(f"a-hl{L_RET}", f"a-t{L_RET}", "c2-c"), hold=0.3),
    P("ועכשיו נעקוב. <code>a</code> נבנה עם ארבע, ו-<code>b</code> עם שבע: פלוס ארבע, פלוס שבע.",
      say=f"ועכשיו נעקוב. {L['a']} נבנה עם ארבע, ו{L['b']} עם שבע: {PLUS} ארבע, {PLUS} שבע.",
      do=hide(f"a-hl{L_RET}") + show(f"a-hl{L_A}", f"a-hl{L_B}", "ao-o0", "ao-o1")),
    P("<code>b = a</code> היא השמה. <code>b</code> משחרר את הבלוק שלו, מינוס שבע, ומקבל בלוק חדש עם ארבע.",
      say=f"{L['b']} שווה {L['a']} היא השמה. {L['b']} משחרר את הבלוק שלו, {MINUS} שבע, ומקבל בלוק חדש עם ארבע.",
      do=hide(f"a-hl{L_A}", f"a-hl{L_B}") + show(f"a-hl{L_BA}", "ao-o2", "ao-o3")),
    P("<code>b = b</code> היא השמה עצמית. הבדיקה בצעד הראשון מדלגת על הכול, ולא מודפס כלום.",
      say=f"{L['b']} שווה {L['b']} היא השמה עצמית. הבדיקה בצעד הראשון מדלגת על הכול, ולא מודפס כלום.",
      do=hide(f"a-hl{L_BA}") + show(f"a-hl{L_BB}", f"a-hl{L_IF}")),
    P("בסוף נהרסים <code>b</code> ואז <code>a</code>, וכל אחד משחרר בלוק משלו: מינוס ארבע, פעמיים.",
      say=f"בסוף נהרסים {L['b']} ואז {L['a']}, וכל אחד משחרר בלוק משלו: {MINUS} ארבע, פעמיים.",
      do=hide(f"a-hl{L_BB}", f"a-hl{L_IF}") + show(f"a-hl{L_DT}", f"a-t{L_DT}", "ao-o4", "ao-o5")),
    P("שלוש הקצאות ושלושה שחרורים. כל בלוק שוחרר בדיוק פעם אחת, וזה כל העניין.",
      do=hide(f"a-hl{L_DT}") + show("c3-c"), hold=0.4),
], stage=f'<div class="cx-stack">{code1}{out1}</div>',
   panel=st.card("c1-c", "ex", "בנאי העתקה: רק <b>מקצה ומעתיק</b>")
         + st.card("c2-c", "rule", "🔑 השמה: בדיקה, שחרור, הקצאה והעתקה, <code>return *this;</code>")
         + st.card("c3-c", "rule", "🔑 מספר ה-<code>+</code> שווה למספר ה-<code>-</code>"))

exam = Scene("exam", "שאלה בסגנון מבחן", [
    P("ועכשיו שאלה בסגנון מבחן. המונה <code>live</code> סופר בלוקים שהוקצו ועוד לא שוחררו. מה מודפס?",
      say="ועכשיו שאלה בסגנון מבחן. המונה לַייב סופר בלוקים שהוקצו ועוד לא שוחררו. מה מודפס?", do=show("e")),
    P("בנאי ההעתקה והורס תקינים. נסתכל על אופרטור ההשמה.", do=show(f"e-hl{E_OP}")),
    P("יש בדיקה של השמה עצמית, הקצאה והעתקה, ו-<code>return *this</code>. מה חסר?",
      say="יש בדיקה של השמה עצמית, הקצאה והעתקה, והחזרה של האובייקט עצמו. מה חסר?",
      do=hide(f"e-hl{E_OP}") + show(f"e-hl{E_IF}")),
    P("הצעד השני: אין שחרור של הבלוק הישן.", do=show(f"e-t{E_IF}", "e1-c"), hold=0.3),
    P("עוקבים. <code>a</code> ו-<code>b</code> נבנים: שני בלוקים חיים.",
      say=f"עוקבים. {L['a']} ו{L['b']} נבנים: שני בלוקים חיים.", do=hide(f"e-hl{E_IF}") + show("e-hl15")),
    P("<code>a = b</code> מקצה בלוק שלישי ל-<code>a</code>, והבלוק הישן שלו נשאר בלי אף מצביע אליו.",
      say=f"{L['a']} שווה {L['b']} מקצה בלוק שלישי ל{L['a']}, והבלוק הישן שלו נשאר בלי אף מצביע אליו.",
      do=hide("e-hl15") + show(f"e-hl{E_AS}", f"e-t{E_AS}")),
    P("בסוף הבלוק הפנימי נהרסים שני האובייקטים, וכל אחד משחרר את הבלוק הנוכחי שלו.",
      do=hide(f"e-hl{E_AS}") + show(f"e-hl{E_END}", f"e-t{E_END}")),
    P("שלוש הקצאות, שני שחרורים. נשאר בלוק אחד חי: התכנית מדפיסה אחת.",
      do=hide(f"e-hl{E_END}") + show(f"e-hl{E_OUT}", "q-ok-b"), hold=0.3),
    P("אפס הוא מה שהיה מודפס עם השחרור החסר. ושימו לב: אין כאן שחרור כפול, אלא דליפת זיכרון.",
      do=show("q-x-a", "e2-c")),
    P("שתיים ושלוש מתעלמות מההורסים, או סופרות הקצאות במקום בלוקים חיים.", do=show("q-x-c", "q-x-d"), hold=0.5),
], stage=f'<div class="cx-stack">{code_ex}</div>',
   panel='<div class="qstem"><span class="qid">בסגנון מבחן</span>מה מדפיסה התכנית?</div>'
         + st.options("q", OPTS)
         + st.card("e1-c", "trap", "⚠️ בהשמה חסר <code>delete p;</code> לפני ההקצאה")
         + st.card("e2-c", "ex", "בלי שחרור הישן: דליפה, לא שחרור כפול"))

recap = Scene("recap", "סיכום", [
    P("לסיכום: מחלקה עם בלוק שהוקצה צריכה את שלושת הגדולים: הורס, בנאי העתקה ואופרטור השמה.", do=show("r-1")),
    P("בנאי ההעתקה מקצה בלוק חדש ומעתיק אליו את התוכן.", do=show("r-2")),
    P("ואופרטור ההשמה: בודק השמה עצמית, משחרר את הישן, מקצה ומעתיק, ומחזיר את האובייקט עצמו.", do=show("r-3")),
    P("שכחתם לשחרר? דליפה. שכחתם להקצות? שחרור כפול. נתראה ברמה הבאה.", do=show("r-4"), hold=0.6),
], stage='<div class="cx-stack"><h1>העתקה עמוקה</h1></div>',
   panel=st.card("r-1", "rule", "🔑 הורס + בנאי העתקה + השמה: כולם יחד")
         + st.card("r-2", "ex", "בנאי העתקה: מקצה ומעתיק")
         + st.card("r-3", "rule", "🔑 השמה: בדיקה, שחרור, הקצאה והעתקה, <code>return *this;</code>")
         + st.card("r-4", "trap", "⚠️ בלי שחרור: דליפה. בלי הקצאה חדשה: שחרור כפול"))

VIDEO = Video("K05", "copy_control", "העתקה עמוקה וחוק השלושה", [title, idea, code_scene, exam, recap], bank={})
