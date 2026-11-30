# -*- coding: utf-8 -*-
"""V04 · דריסה שלא קורית — video script (build: tools/video/vid.py V04).

Source: courses/virtual/C04.js (lesson + goal). Exam: an original "בסגנון מבחן" question (bank={}). The plan's
candidate 21B-A-Q16 turned out to be a slicing question (b = d, then b.getN()), not a failed override, and it uses
`void main`; no unused bank question tests a signature that fails to override, so the exam part is original:
A has virtual f(char) and f(int), B writes only f(int); through an A* and on the B object -> "Ac Bi Bi".
Avoided on purpose: the C04 quiz programs (missing const; f(int) vs f(double); override on f(long); default 7/9;
X/Y hiding f(int, int), with and without an X*), the other virtual-course quizzes and the C07 boss items.
Worked examples: Pet::eat(const string&) vs Cat::eat(string) and what `override` does to it; a default argument
greet(int n = 1 / 3); and hiding play(string) behind Cat::play(int), fixed with `using Pet::play;`.
Every output and compile verdict below comes from clang++ (w_code.run / compiles, cached in videos/cpp_cache/).
"""
from vid import P, Scene, Video, show, hide
import stage as st
import w_code as cx
from w_code import LET as L


def ln(src, needle):
    hits = [i + 1 for i, s in enumerate(src.split("\n")) if needle in s]
    assert len(hits) == 1, (needle, hits)
    return hits[0]


# ---------------------------------------------------------------- programs (verified)
SRC1 = """struct Pet {
    virtual void eat(const string& food) { cout << "Pet "; }
};
struct Cat : Pet {
    void eat(string food) { cout << "Cat "; }
};
int main() {
    Cat c;
    Pet* p = &c;
    p->eat("fish");
    c.eat("fish");
}"""
OUT1 = cx.run(SRC1).split()
assert OUT1 == ["Pet", "Cat"]
OVR = SRC1.replace("void eat(string food) {", "void eat(string food) override {")
assert not cx.compiles(OVR)                                            # override: "does not override"
assert any("override" in e for e in cx.errors(OVR))
FIX = SRC1.replace("void eat(string food) {", "void eat(const string& food) override {")
assert cx.run(FIX).split() == ["Cat", "Cat"]                           # same signature: a real override
L1 = {k: ln(SRC1, k) for k in ("virtual void eat", "void eat(string food)", "p->eat", "c.eat")}

SRC2 = """struct Pet {
    virtual void greet(int n = 1) { cout << "Pet" << n << " "; }
};
struct Cat : Pet {
    void greet(int n = 3) { cout << "Cat" << n << " "; }
};
int main() {
    Cat c;
    Pet* p = &c;
    p->greet();
    c.greet();
    p->greet(5);
}"""
OUT2 = cx.run(SRC2).split()
assert OUT2 == ["Cat1", "Cat3", "Cat5"]
L2 = {k: ln(SRC2, k) for k in ("p->greet();", "c.greet();", "p->greet(5);", "int n = 1", "int n = 3")}

SRC3 = """struct Pet {
    void play(int n)    { cout << "int "; }
    void play(string s) { cout << "string "; }
};
struct Cat : Pet {
    void play(int n) { cout << "Cat "; }
};
int main() {
    Cat c;
    c.play(2);
    c.play("ball");
}"""
assert not cx.compiles(SRC3)
assert cx.run(SRC3.replace('    c.play("ball");\n', "")) == "Cat"
USING = SRC3.replace("struct Cat : Pet {\n", "struct Cat : Pet {\n    using Pet::play;\n")
assert cx.run(USING).split() == ["Cat", "string"]
assert cx.run(SRC3.replace('    c.play("ball");', '    Pet& r = c;\n    r.play("ball");')).split() == ["Cat", "string"]
L3 = {k: ln(SRC3, k) for k in ("c.play(2);", 'c.play("ball");', "void play(string s)", "void play(int n) { cout << \"Cat")}

# exam: original, in the style of the exams
EX = """struct A {
    virtual void f(char c) { cout << "Ac "; }
    virtual void f(int i)  { cout << "Ai "; }
};
struct B : A {
    void f(int i) { cout << "Bi "; }
};
int main() {
    B b;
    A* p = &b;
    p->f('x');
    p->f(7);
    b.f('x');
}"""
OUT_EX = cx.run(EX)
assert OUT_EX == "Ac Bi Bi"
OPTS = [("a", "<code>Bi Bi Bi</code>"), ("b", "<code>Ac Bi Bi</code>"), ("c", "<code>Ac Bi Ac</code>"),
        ("d", "שגיאת קומפילציה")]
assert cx.compiles(EX) and OUT_EX not in ("Bi Bi Bi", "Ac Bi Ac")
# the reasons: f(char) is not overridden by f(int); B::f hides A::f(char), so b.f('x') converts 'x' to int
assert cx.run(EX.replace("    void f(int i) { cout << \"Bi \"; }", "    void f(int i) { cout << \"Bi \"; }\n    void f(char c) { cout << \"Bc \"; }")) == "Bc Bi Bc"
assert cx.run(EX.replace("struct B : A {\n", "struct B : A {\n    using A::f;\n")) == "Ac Bi Ac"
E = {k: ln(EX, k) for k in ("f(char c)", "f(int i)  {", "void f(int i) { cout << \"Bi", "p->f('x');", "p->f(7);", "b.f('x');")}

EPX, EBX = E["p->f('x');"], E["b.f('x');"]

# ---------------------------------------------------------------- stage pieces
code1 = cx.code("a", SRC1, size=27, tags={L1["p->eat"]: ("Pet", "none"), L1["c.eat"]: ("Cat", "ok")})
out1 = cx.outstrip("ao", OUT1)
code2 = cx.code("b", SRC2, size=27, tags={L2["p->greet();"]: ("Cat1", "ok"), L2["c.greet();"]: ("Cat3", "ok"),
                                          L2["p->greet(5);"]: ("Cat5", "ok")})
out2 = cx.outstrip("bo", OUT2)
code3 = cx.code("c", SRC3, size=28, tags={L3["c.play(2);"]: ("Cat", "ok"), L3['c.play("ball");']: ("שגיאת קומפילציה", "bad")})
code_ex = cx.code("e", EX, size=28, tags={E["p->f('x');"]: ("Ac", "none"), E["p->f(7);"]: ("Bi", "ok"),
                                          E["b.f('x');"]: ("Bi", "ok")})
SIG = """virtual void eat(const string& food)
        void eat(string food)"""
code_sig = cx.code("i", SIG, numbers=False, size=34)

PET, CAT, EAT, GREET, PLAY = "פֶּט", "קֶט", "אִיט", "גְרִיט", "פְּלֵיי"
STR = "סְטְרִינְג"


# ---------------------------------------------------------------- scenes
title = Scene("title", "", [
    P("בסרטון הזה נראה מקרים שבהם נראה שיש דריסה, אבל היא לא קורית."),
    P("חתימה שונה בפרט קטן, ערך ברירת מחדל, ושם שמסתיר שמות אחרים."),
    P("ובסוף נפתור שאלה בסגנון מבחן שמשלבת את כולם.", hold=0.4),
], stage='<div class="kicker">V04 · פונקציות וירטואליות ופולימורפיזם</div><h1>דריסה שלא קורית</h1>'
         '<p>לזהות חתימות שלא דורסות, ערכי ברירת מחדל והסתרת שמות.</p>', layout="title")

idea = Scene("idea", "הרעיון", [
    P("דריסה קורית רק כשהחתימה של הנגזרת זהה **לגמרי** לחתימה הוירטואלית של האב.", do=show("i")),
    P("אותו שם, אותם טיפוסי פרמטרים בדיוק, ואותו קוֹנְסְט בסוף הפונקציה.", do=show("i-c1")),
    P("כל הבדל, אפילו קטן, יוצר פונקציה **חדשה** בנגזרת, שאין לה שום קשר לפונקציה של האב.", do=show("i-c2")),
    P("והקומפיילר לא מזהיר. הוא בטוח שהתכוונתם לפונקציה חדשה.", hold=0.2),
    P("לכן כשציפיתם לגרסה של הנגזרת וקיבלתם את של האב, משווים את החתימות אות באות.", do=show("i-c3"), hold=0.4),
], stage=f'<div class="cx-stack">{code_sig}</div>',
   panel=st.card("i-c1", "ex", "שם · טיפוסי פרמטרים · <code>const</code>")
         + st.card("i-c2", "trap", "⚠️ הבדל קטן = פונקציה חדשה, לא דריסה")
         + st.card("i-c3", "rule", "🔑 לא קיבלתם את הנגזרת? משווים חתימה אות באות"))

ex1 = Scene("ex1", "חתימה כמעט זהה", [
    P("ב<code>Pet</code> הפונקציה <code>eat</code> וירטואלית, ומקבלת <code>const string&</code>.",
      say=f"ב{PET} הפונקציה {EAT} וירטואלית, ומקבלת הפניה קבועה ל{STR}.", do=show("a", "ao", f"a-hl{L1['virtual void eat']}")),
    P("<code>Cat</code> כתבה <code>eat</code> שמקבלת <code>string</code> לפי ערך. נראה אותו דבר, נכון?",
      say=f"{CAT} כתבה {EAT} שמקבלת {STR} לפי ערך. נראה אותו דבר, נכון?",
      do=hide(f"a-hl{L1['virtual void eat']}") + show(f"a-hl{L1['void eat(string food)']}")),
    P("לא. סוג הפרמטר שונה, ולכן זו פונקציה חדשה, ולא דריסה.", do=show("a1-c"), hold=0.2),
    P("<code>p->eat</code>: דרך <code>Pet*</code> רואים רק את הגרסה של האב, ואף אחד לא דרס אותה. <code>Pet</code>.",
      say=f"{EAT} דרך {L['p']}: דרך מצביע ל{PET} רואים רק את הוירטואלית של {PET}, ואף אחד לא דרס אותה. {PET}.",
      do=hide(f"a-hl{L1['void eat(string food)']}") + show(f"a-hl{L1['p->eat']}", f"a-t{L1['p->eat']}", "ao-o0")),
    P("<code>c.eat</code>: על החתול עצמו נמצאת הפונקציה של <code>Cat</code>. <code>Cat</code>.",
      say=f"{EAT} על {L['c']}: על החתול עצמו נמצאת הפונקציה של {CAT}. {CAT}.",
      do=hide(f"a-hl{L1['p->eat']}") + show(f"a-hl{L1['c.eat']}", f"a-t{L1['c.eat']}", "ao-o1"), hold=0.3),
    P("הפתרון: לכתוב <code>override</code> בסוף החתימה בנגזרת.",
      say="הפתרון: לכתוב אוֹבֶרְרַייד בסוף החתימה בנגזרת.", do=hide(f"a-hl{L1['c.eat']}") + show("a2-c")),
    P("זו בקשה מהקומפיילר לוודא שיש באב פונקציה וירטואלית עם אותה חתימה. כאן אין, ולכן נקבל שגיאת קומפילציה.",
      hold=0.2),
    P("ושגיאה עדיפה בהרבה על תכנית שמדפיסה בשקט את הגרסה הלא נכונה.", hold=0.4),
], stage=f'<div class="cx-stack">{code1}{out1}</div>',
   panel=st.card("a1-c", "trap", "⚠️ <code>const string&amp;</code> מול <code>string</code>: שתי פונקציות שונות")
         + st.card("a2-c", "rule", "🔑 <code>override</code>: אין מה לדרוס? שגיאת קומפילציה"))

ex2 = Scene("ex2", "ערך ברירת מחדל", [
    P("עכשיו הדריסה תקינה, אבל לכל גרסה יש ערך ברירת מחדל אחר: 1 אצל <code>Pet</code>, ו-3 אצל <code>Cat</code>.",
      say=f"עכשיו הדריסה תקינה, אבל לכל גרסה יש ערך ברירת מחדל אחר: אחת אצל {PET}, ושלוש אצל {CAT}.",
      do=show("b", "bo", f"b-hl{L2['int n = 1']}", f"b-hl{L2['int n = 3']}")),
    P("<code>p->greet()</code>: הגוף נבחר בזמן ריצה, ולכן רץ הגוף של <code>Cat</code>.",
      say=f"{GREET} דרך {L['p']}: הגוף נבחר בזמן ריצה, ולכן רץ הגוף של {CAT}.",
      do=hide(f"b-hl{L2['int n = 1']}", f"b-hl{L2['int n = 3']}") + show(f"b-hl{L2['p->greet();']}")),
    P("אבל את הארגומנט החסר הקומפיילר משלים מראש, לפי הטיפוס המוצהר <code>Pet*</code>. לכן 1.",
      say=f"אבל את הארגומנט החסר הקומפיילר משלים מראש, לפי הטיפוס המוצהר, {PET} כוכבית. לכן אחת.",
      do=show(f"b-t{L2['p->greet();']}", "bo-o0", "b1-c")),
    P("התוצאה מעורבבת: גוף של <code>Cat</code>, עם ערך של <code>Pet</code>.",
      say=f"התוצאה מעורבבת: גוף של {CAT}, עם ערך של {PET}.", hold=0.2),
    P("<code>c.greet()</code>: הטיפוס המוצהר הוא <code>Cat</code>, אז הערך 3.",
      say=f"{GREET} על {L['c']}: הטיפוס המוצהר הוא {CAT}, אז הערך שלוש.",
      do=hide(f"b-hl{L2['p->greet();']}") + show(f"b-hl{L2['c.greet();']}", f"b-t{L2['c.greet();']}", "bo-o1")),
    P("וכשמעבירים ערך בעצמכם, כמו 5, ברירת המחדל לא משחקת בכלל.",
      say="וכשמעבירים ערך בעצמכם, כמו חמש, ברירת המחדל לא משחקת בכלל.",
      do=hide(f"b-hl{L2['c.greet();']}") + show(f"b-hl{L2['p->greet(5);']}", f"b-t{L2['p->greet(5);']}", "bo-o2"),
      hold=0.4),
], stage=f'<div class="cx-stack">{code2}{out2}</div>',
   panel=st.card("b1-c", "rule", "🔑 גוף: בזמן ריצה. ברירת מחדל: בקומפילציה, לפי המוצהר."))

trap = Scene("trap", "שם שמסתיר", [
    P("מלכודת אחרונה. ל<code>Pet</code> יש שתי פונקציות <code>play</code>: עם <code>int</code>, ועם <code>string</code>.",
      say=f"מלכודת אחרונה. ל{PET} יש שתי פונקציות בשם {PLAY}: אחת עם אינט, ואחת עם {STR}.", do=show("c")),
    P("<code>Cat</code> כותבת רק את הגרסה עם <code>int</code>.",
      say=f"{CAT} כותבת רק את הגרסה עם אינט.", do=show(f"c-hl{L3['void play(int n) { cout << \"Cat']}")),
    P("<code>c.play(2)</code> עובדת, ומדפיסה <code>Cat</code>.",
      say=f"{PLAY} על {L['c']} עם שתיים עובדת, ומדפיסה {CAT}.",
      do=hide(f"c-hl{L3['void play(int n) { cout << \"Cat']}") + show(f"c-hl{L3['c.play(2);']}", f"c-t{L3['c.play(2);']}")),
    P("אבל <code>c.play(\"ball\")</code> לא מתקמפלת, למרות ש<code>Pet</code> כתבה בדיוק גרסה כזאת.",
      say=f"אבל {PLAY} על {L['c']} עם מחרוזת לא מתקמפלת, למרות ש{PET} כתבה בדיוק גרסה כזאת.",
      do=hide(f"c-hl{L3['c.play(2);']}") + show(f"c-hl{L3['c.play(\"ball\");']}", f"c-t{L3['c.play(\"ball\");']}")),
    P("הסיבה: הקומפיילר מחפש את השם <code>play</code> קודם ב<code>Cat</code>. ברגע שמצא שם כזה, הוא מפסיק לחפש למעלה.",
      say=f"הסיבה: הקומפיילר מחפש את השם {PLAY} קודם ב{CAT}. ברגע שמצא שם כזה, הוא מפסיק לחפש למעלה.",
      do=show("c1-c")),
    P("כך השם בנגזרת **מסתיר** את כל הגרסאות של האב, ושום גרסה שם לא מקבלת מחרוזת.", hold=0.2),
    P("התיקון: השורה <code>using Pet::play;</code> בתוך <code>Cat</code> מחזירה את הגרסאות של האב.",
      say=f"התיקון: השורה יוּזִינְג {PET} נקודתיים {PLAY}, בתוך {CAT}, מחזירה את הגרסאות של האב.", do=show("c2-c"),
      hold=0.4),
], stage=f'<div class="cx-stack">{code3}</div>',
   panel=st.card("c1-c", "trap", "⚠️ שם בנגזרת מסתיר את <b>כל</b> הגרסאות של האב באותו שם")
         + st.card("c2-c", "rule", "🔑 <code>using Pet::play;</code> מחזירה אותן"))

exam = Scene("exam", "שאלה בסגנון מבחן", [
    P("ועכשיו שאלה בסגנון מבחן: מה מדפיסה התכנית?", do=show("e")),
    P("ל-<code>A</code> יש שתי וירטואליות בשם <code>f</code>: אחת מקבלת <code>char</code>, ואחת <code>int</code>.",
      say=f"ל{L['a']} יש שתי פונקציות וירטואליות בשם {L['f']}: אחת מקבלת תו, ואחת מקבלת אינט.",
      do=show(f"e-hl{E['f(char c)']}", f"e-hl{E['f(int i)  {']}")),
    P("<code>B</code> כותבת רק <code>f(int)</code>, ולכן היא דורסת רק אותה.",
      say=f"{L['b']} כותבת רק את הגרסה עם אינט, ולכן היא דורסת רק אותה.",
      do=hide(f"e-hl{E['f(char c)']}", f"e-hl{E['f(int i)  {']}") + show(f"e-hl{E['void f(int i) { cout << \"Bi']}")),
    P("<code>p->f('x')</code>: דרך <code>A*</code> רואים את שתי הגרסאות, ותו מתאים בדיוק לגרסה עם <code>char</code>.",
      say=f"{L['f']} דרך {L['p']} עם התו {L['x']}: דרך מצביע ל{L['a']} רואים את שתי הגרסאות, ותו מתאים בדיוק לגרסה עם תו.",
      do=hide(f"e-hl{E['void f(int i) { cout << \"Bi']}") + show(f"e-hl{EPX}")),
    P("אף אחד לא דרס אותה, ולכן מודפס <code>Ac</code>.", say=f"אף אחד לא דרס אותה, ולכן מודפס {L['a']} {L['c']}.",
      do=show(f"e-t{EPX}")),
    P("<code>p->f(7)</code>: הגרסה עם <code>int</code>, ו-<code>B</code> דרסה אותה. מודפס <code>Bi</code>.",
      say=f"{L['f']} דרך {L['p']} עם שבע: הגרסה עם אינט, ו{L['b']} דרסה אותה. מודפס {L['b']} {L['i']}.",
      do=hide(f"e-hl{EPX}") + show(f"e-hl{E['p->f(7);']}", f"e-t{E['p->f(7);']}")),
    P("ו-<code>b.f('x')</code>: החיפוש מתחיל ב-<code>B</code>, והשם <code>f</code> שלה מסתיר את שתי הגרסאות של האב.",
      say=f"ו{L['f']} על {L['b']} עם התו: החיפוש מתחיל ב{L['b']}, והשם {L['f']} שלה מסתיר את שתי הגרסאות של האב.",
      do=hide(f"e-hl{E['p->f(7);']}") + show(f"e-hl{EBX}")),
    P("נשארה רק <code>f(int)</code>, והתו מומר למספר שלם. אין שגיאה, ומודפס <code>Bi</code>.",
      say=f"נשארה רק הגרסה עם אינט, והתו מומר למספר שלם. אין שגיאה, ומודפס {L['b']} {L['i']}.",
      do=show(f"e-t{EBX}")),
    P("הפלט: <code>Ac Bi Bi</code>.", say=f"הפלט: {L['a']} {L['c']}, {L['b']} {L['i']}, {L['b']} {L['i']}.",
      do=hide(f"e-hl{EBX}") + show("q-ok-b"), hold=0.3),
    P("<code>Bi Bi Bi</code> מניחה שגרסת ה-<code>int</code> דרסה גם את גרסת ה-<code>char</code>.",
      say=f"שלוש פעמים {L['b']} {L['i']} מניחה שהגרסה עם אינט דרסה גם את הגרסה עם תו.", do=show("q-x-a")),
    P("<code>Ac</code> בסוף שוכחת שהשם ב-<code>B</code> מסתיר. ושגיאה הייתה רק אם שום גרסה לא הייתה מתאימה.",
      say=f"{L['a']} {L['c']} בסוף שוכחת שהשם ב{L['b']} מסתיר. ושגיאה הייתה רק אם שום גרסה לא הייתה מתאימה.",
      do=show("q-x-c", "q-x-d"), hold=0.5),
], stage=f'<div class="cx-stack">{code_ex}</div>',
   panel='<div class="qstem"><span class="qid">בסגנון מבחן</span>מה מדפיסה התכנית הבאה?</div>' + st.options("q", OPTS))

recap = Scene("recap", "סיכום", [
    P("לסיכום: דריסה דורשת חתימה זהה לגמרי. שם, טיפוסי פרמטרים, וקוֹנְסְט.", do=show("r-1")),
    P("כל הבדל יוצר פונקציה חדשה בשקט, והמילה אוֹבֶרְרַייד הופכת את זה לשגיאת קומפילציה.", do=show("r-2")),
    P("ערך ברירת מחדל נקבע לפי הטיפוס המוצהר, גם כשהגוף של הנגזרת.", do=show("r-3")),
    P("ושם בנגזרת מסתיר את כל הגרסאות של האב באותו שם. נתראה ברמה הבאה.", do=show("r-4"), hold=0.6),
], stage=f'<div class="cx-stack">{cx.code("r", SIG, numbers=False, size=34)}</div>',
   panel=st.card("r-1", "rule", "🔑 דריסה = חתימה זהה לגמרי")
         + st.card("r-2", "ex", "<code>override</code> תופסת דריסה שלא קרתה")
         + st.card("r-3", "trap", "⚠️ ברירת מחדל: לפי הטיפוס המוצהר")
         + st.card("r-4", "trap", "⚠️ שם בנגזרת מסתיר את הגרסאות של האב"))

VIDEO = Video("V04", "virtual", "דריסה שלא קורית", [title, idea, ex1, ex2, trap, exam, recap], bank={})
