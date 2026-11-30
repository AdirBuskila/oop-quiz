# -*- coding: utf-8 -*-
"""V02 · דריסה לאורך הירושה — video script (build: tools/video/vid.py V02).

Source: courses/virtual/C02.js (lesson + goal). Exam anchor: 23B-B-Q10 (A has virtual f and plain g; B inherits f
without overriding; C overrides both; t(&c) through an A*: "10  C.f  A.g"), which no guided quiz uses. It is not a
twin of the boss item 20B-A-Q15 (an X* array with virtual f and plain f1): different program and question.
Avoided on purpose: the C02 quiz programs (X/Y/Z all overriding; Z without f under Y; A::f() called from B::f; the
run()/step() skeleton; the S/T/U array building 3123), the other virtual-course quizzes and the C07 boss items.
Worked examples use a new chain Animal -> Dog -> Puppy where the MIDDLE class does not override, then a chain where
each override first calls its parent's version with a qualified name.
Every output below comes from clang++ (w_code.run, cached in videos/cpp_cache/).
"""
from vid import P, Scene, Video, show, hide, BANK
import re
import stage as st
import w_code as cx
import w_virtual as vt
from w_code import LET as L


def ln(src, needle):
    hits = [i + 1 for i, s in enumerate(src.split("\n")) if needle in s]
    assert len(hits) == 1, (needle, hits)
    return hits[0]


# ---------------------------------------------------------------- programs (verified)
SRC1 = """struct Animal { virtual void hi() { cout << "Animal "; } };
struct Dog : Animal { };
struct Puppy : Dog { void hi() { cout << "Puppy "; } };
int main() {
    Animal* a = new Dog;
    Animal* b = new Puppy;
    Dog* c = new Puppy;
    a->hi();
    b->hi();
    c->hi();
}"""
OUT1 = cx.run(SRC1).split()
assert OUT1 == ["Animal", "Puppy", "Puppy"]
# the reason for c->hi(): hi stays virtual in Dog because Animal declared it virtual; without that, Dog* -> Animal::hi
assert cx.run(SRC1.replace("virtual ", "")).split() == ["Animal", "Animal", "Animal"]
CALLS1 = ["a->hi();", "b->hi();", "c->hi();"]
L1 = [ln(SRC1, c) for c in CALLS1]

SRC2 = """struct Animal { virtual void hi() { cout << "Animal "; } };
struct Dog : Animal {
    void hi() { Animal::hi(); cout << "Dog "; }
};
struct Puppy : Dog {
    void hi() { Dog::hi(); cout << "Puppy "; }
};
int main() {
    Animal* p = new Puppy;
    p->hi();
}"""
OUT2 = cx.run(SRC2).split()
assert OUT2 == ["Animal", "Dog", "Puppy"]
# the trap: without "Dog::" the call inside Puppy::hi is this->hi() again, i.e. Puppy::hi calls itself.
# shown with a guard so that it stops: it never reaches Dog or Animal.
GUARD = SRC2.replace("    void hi() { Dog::hi(); cout << \"Puppy \"; }",
                                                           "    int n = 0;\n    void hi() { if (++n < 4) hi(); cout << \"Puppy \"; }")
assert cx.run(GUARD).split() == ["Puppy"] * 4
L2 = {k: ln(SRC2, k) for k in ("Animal::hi();", "Dog::hi();", "p->hi();")}

# exam 23B-B-Q10
Q = BANK["23B-B-Q10"]
EXQ = re.search(r"```cpp\n(.*?)\n```", Q["question"], re.S).group(1)
EX = """class A { public:
    int a;
    A() { a = 0; }
    A(int i) { a = i; }
    virtual void f() const { cout << " A.f "; }
    void g() const { cout << " A.g "; }
};
class B : public A { public:
    B(int i) : A(i) {}
};
class C : public A { public:
    void f() const { cout << " C.f "; }
    void g() const { cout << " C.g "; }
};
void t(A* p) { p->f(); p->g(); }
int main() {
    B b(10);
    C c;
    cout << b.a + c.a << " ";
    t(&c);
}"""
OUT_EX = cx.run(EX)
assert cx.run(EXQ) == OUT_EX == "10 C.f A.g"                    # the compact copy on screen prints what the exam prints
OPT = {o["id"]: o["value"] for o in Q["options"]}
assert Q["correctId"] == "a" and " ".join(OPT["a"].split()) == OUT_EX
assert OPT["b"] == OPT["c"]                                     # two options are printed identically in the exam
assert cx.run(EX.replace("    void g() const { cout << \" A.g \"; }", "    virtual void g() const { cout << \" A.g \"; }")) \
    == "10 C.f C.g"                                             # C.g would need g to be virtual in A
assert cx.run(EX.replace("    cout << b.a + c.a << \" \";\n", "    cout << c.a << \" \";\n")).split()[0] == "0"   # C() runs A()
OPTS = [(o["id"], f'<code>{" ".join(o["value"].split())}</code>' if o["id"] != "d" else "<code>-858993450 C.f C.g</code>")
        for o in Q["options"]]
E = {k: ln(EX, k) for k in ("virtual void f()", "void g() const { cout << \" A.g", "B(int i)", "class C",
                            "void t(A* p)", "B b(10);", "C c;", "cout << b.a", "t(&c);", "A() { a = 0; }",
                            "void f() const { cout << \" C.f", "void g() const { cout << \" C.g")}

# ---------------------------------------------------------------- stage pieces
code1 = cx.code("a", SRC1, size=27, tags={L1[0]: ("Animal::hi", "none"), L1[1]: ("Puppy::hi", "ok"),
                                          L1[2]: ("Puppy::hi", "ok")})
out1 = cx.outstrip("ao", OUT1)
chain1 = vt.chain("ich", [("Animal", "virtual void hi()"), ("Dog", ""), ("Puppy", "void hi()")], size=30)
code2 = cx.code("b", SRC2, size=28)
out2 = cx.outstrip("bo", OUT2)
code_ex = cx.code("e", EX, size=22, tags={E["B b(10);"]: ("a = 10", "none"), E["C c;"]: ("a = 0", "none"),
                                          E["void t(A* p)"]: ("C.f · A.g", "ok")})

AN, DOG, PUP, HI = "אֶנִימַל", "דוֹג", "פַּאפִּי", "הַאי"


# ---------------------------------------------------------------- scenes
title = Scene("title", "", [
    P("בסרטון הזה נעקוב אחרי פונקציה וירטואלית לאורך שרשרת של כמה דורות של ירושה."),
    P("נראה איזו גרסה נבחרת כשמחלקה באמצע לא כותבת גרסה משלה, ואיך קוראים לגרסה של האב מתוך דריסה."),
    P("ובסוף נפתור שאלה אמיתית ממבחן.", hold=0.4),
], stage='<div class="kicker">V02 · פונקציות וירטואליות ופולימורפיזם</div><h1>דריסה לאורך הירושה</h1>'
         '<p>לעקוב אחרי דריסה בשרשרת של כמה מחלקות ולקרוא לגרסת האב מתוך דריסה.</p>', layout="title")

idea = Scene("idea", "הרעיון", [
    P("דריסה היא גרסה חדשה לפונקציה וירטואלית, עם אותה חתימה בדיוק: אותו שם ואותם פרמטרים.", do=show("ch-w")),
    P("ופונקציה שהייתה וירטואלית אצל האב נשארת וירטואלית בכל הדורות שאחריו, גם בלי לכתוב שוב את המילה.",
      do=show("i-c1")),
    P("איך יודעים איזו גרסה תרוץ? מתחילים מהטיפוס **האמיתי** של האובייקט.", do=show("i-c2")),
    P("אם המחלקה הזאת כתבה גרסה משלה, היא רצה. אם לא, עולים דור אחד למעלה, ובודקים שוב.", hold=0.2),
    P("והגרסה הראשונה שמוצאים בדרך למעלה, היא זו שרצה.", do=show("i-c3"), hold=0.4),
], stage=f'<div id="ch-w" class="h">{chain1}</div>',
   panel=st.card("i-c1", "ex", "<code>virtual</code> באב = וירטואלית בכל הנגזרות")
         + st.card("i-c2", "rule", "🔑 מתחילים מהטיפוס האמיתי ועולים למעלה")
         + st.card("i-c3", "rule", "🔑 הגרסה הראשונה שנכתבה בדרך היא שרצה"))

ex1 = Scene("ex1", "שרשרת של שלושה", [
    P("<code>Animal</code> מגדירה <code>hi</code> וירטואלית. <code>Dog</code> יורשת ולא כותבת כלום. <code>Puppy</code> דורסת.",
      say=f"{AN} מגדירה {HI} וירטואלית. {DOG} יורשת ממנה ולא כותבת כלום. ו{PUP} דורסת.", do=show("a", "ao")),
    P("<code>a</code> מצביע על <code>Dog</code>. ל<code>Dog</code> אין גרסה משלה, אז עולים ל<code>Animal</code>.",
      say=f"{L['a']} מצביע על {DOG}. ל{DOG} אין גרסה משלה, אז עולים ל{AN}.",
      do=show(f"a-hl{L1[0]}", "ch-k1")),
    P("ושם יש גרסה. מודפס <code>Animal</code>.", say=f"ושם יש גרסה. מודפס {AN}.",
      do=hide("ch-k1") + show("ch-k0", f"a-t{L1[0]}", "ao-o0"), hold=0.2),
    P("<code>b</code> מצביע על <code>Puppy</code>, ול<code>Puppy</code> יש גרסה משלה. מודפס <code>Puppy</code>.",
      say=f"{L['b']} מצביע על {PUP}, ול{PUP} יש גרסה משלה. מודפס {PUP}.",
      do=hide("ch-k0", f"a-hl{L1[0]}") + show(f"a-hl{L1[1]}", "ch-k2", f"a-t{L1[1]}", "ao-o1")),
    P("ועכשיו <code>c</code>: הוא מוצהר <code>Dog*</code>, ו<code>Dog</code> לא כתבה <code>virtual</code> ולא דרסה.",
      say=f"ועכשיו {L['c']}: הוא מוצהר {DOG} כוכבית, ו{DOG} לא כתבה וירטואלית ולא דרסה.",
      do=hide(f"a-hl{L1[1]}", "ch-k2") + show(f"a-hl{L1[2]}", "ch-k1")),
    P("לא משנה. <code>hi</code> וירטואלית כבר מ<code>Animal</code>, ו<code>Dog</code> יורשת אותה כוירטואלית.",
      say=f"לא משנה. {HI} וירטואלית כבר מ{AN}, ו{DOG} יורשת אותה כוירטואלית.", do=show("a1-c")),
    P("אז מתחילים מהאובייקט האמיתי, <code>Puppy</code>, ומודפס <code>Puppy</code>.",
      say=f"אז מתחילים מהאובייקט האמיתי, {PUP}, ומודפס {PUP}.",
      do=hide("ch-k1") + show("ch-k2", f"a-t{L1[2]}", "ao-o2"), hold=0.3),
    P("אילו <code>hi</code> לא הייתה וירטואלית, שלוש הקריאות היו מדפיסות <code>Animal</code>.",
      say=f"אילו {HI} לא הייתה וירטואלית, שלוש הקריאות היו מדפיסות {AN}.", do=hide("ch-k2", f"a-hl{L1[2]}"),
      hold=0.4),
], stage=f'<div class="cx-stack">{code1}{out1}</div>',
   panel=f'<div class="cx-stack">{vt.chain("ch", [("Animal", "virtual void hi()"), ("Dog", ""), ("Puppy", "void hi()")], size=28)}</div>'
         + st.card("a1-c", "rule", "🔑 וירטואלית פעם אחת, וירטואלית לתמיד"))

ex2 = Scene("ex2", "קריאה לגרסת האב", [
    P("לפעמים דריסה רוצה להוסיף על הגרסה של האב, ולא להחליף אותה.", do=show("b")),
    P("כאן כל דריסה מתחילה בקריאה לגרסה של האב שלה, עם **שם מלא**: <code>Animal::hi()</code> ו-<code>Dog::hi()</code>.",
      say=f"כאן כל דריסה מתחילה בקריאה לגרסה של האב שלה, עם שם מלא: {AN} נקודתיים {HI}, ו{DOG} נקודתיים {HI}.",
      do=show(f"b-hl{L2['Animal::hi();']}", f"b-hl{L2['Dog::hi();']}")),
    P("<code>p->hi()</code>: האובייקט האמיתי הוא <code>Puppy</code>, ולכן רצה הגרסה של <code>Puppy</code>.",
      say=f"{L['p']} חץ {HI}: האובייקט האמיתי הוא {PUP}, ולכן רצה הגרסה של {PUP}.",
      do=hide(f"b-hl{L2['Animal::hi();']}", f"b-hl{L2['Dog::hi();']}") + show(f"b-hl{L2['p->hi();']}")),
    P("אבל השורה הראשונה שלה קוראת ל<code>Dog::hi</code>, עוד לפני שהיא מדפיסה משהו.",
      say=f"אבל הפקודה הראשונה שלה קוראת לגרסה של {DOG}, עוד לפני שהיא מדפיסה משהו.",
      do=hide(f"b-hl{L2['p->hi();']}") + show(f"b-hl{L2['Dog::hi();']}")),
    P("ו<code>Dog::hi</code> מתחילה בקריאה ל<code>Animal::hi</code>, שמדפיסה <code>Animal</code>.",
      say=f"והגרסה של {DOG} מתחילה בקריאה לגרסה של {AN}, שמדפיסה {AN}.",
      do=hide(f"b-hl{L2['Dog::hi();']}") + show(f"b-hl{L2['Animal::hi();']}", "bo-o0")),
    P("חוזרים ל<code>Dog::hi</code>, שמדפיסה <code>Dog</code>, ורק בסוף <code>Puppy</code>.",
      say=f"חוזרים לגרסה של {DOG}, שמדפיסה {DOG}, ורק בסוף {PUP}.", do=show("bo-o1", "bo-o2")),
    P("כלומר הקריאה התחילה למטה, אבל ההדפסה מתחילה מלמעלה: <code>Animal Dog Puppy</code>.",
      say=f"כלומר הקריאה התחילה למטה, אבל ההדפסה מתחילה מלמעלה: {AN}, {DOG}, {PUP}.",
      do=hide(f"b-hl{L2['Animal::hi();']}") + show("b1-c"), hold=0.3),
    P("ולמה חייבים את השם המלא? כי <code>hi()</code> לבד היא קריאה וירטואלית דרך <code>this</code>.",
      say=f"ולמה חייבים את השם המלא? כי {HI} לבד, היא קריאה וירטואלית דרך דיס.", do=show("b2-c")),
    P("האובייקט הוא <code>Puppy</code>, אז <code>Puppy::hi</code> הייתה קוראת לעצמה שוב ושוב, ולא מגיעה לאב.",
      say=f"האובייקט הוא {PUP}, אז הגרסה של {PUP} הייתה קוראת לעצמה שוב ושוב, ולא מגיעה לאב.", hold=0.4),
], stage=f'<div class="cx-stack">{code2}{out2}</div>',
   panel=st.card("b1-c", "rule", "🔑 <code>Base::f()</code> מתוך דריסה = הגרסה של האב, בלי בחירה בזמן ריצה")
         + st.card("b2-c", "trap", "⚠️ <code>hi()</code> בלי שם מלא = <code>this->hi()</code>: קריאה עצמית"))

exam = Scene("exam", "שאלה ממבחן", [
    P("שאלה ממבחן: מה מדפיסה התכנית? הקוד כאן מסודר בצפיפות, אבל זהה לקוד שבמבחן.", do=show("e")),
    P("ב<code>A</code>, הפונקציה <code>f</code> וירטואלית, ו<code>g</code> רגילה.",
      say=f"ב{L['a']}, הפונקציה {L['f']} וירטואלית, ו{L['g']} רגילה.",
      do=show(f"e-hl{E['virtual void f()']}", f"e-hl{E['void g() const { cout << \" A.g']}")),
    P("<code>B</code> לא כותבת אף אחת מהן. <code>C</code> כותבת את שתיהן.",
      say=f"{L['b']} לא כותבת אף אחת מהן. {L['c']} כותבת את שתיהן.",
      do=hide(f"e-hl{E['virtual void f()']}", f"e-hl{E['void g() const { cout << \" A.g']}")
      + show(f"e-hl{E['B(int i)']}", f"e-hl{E['void f() const { cout << \" C.f']}", f"e-hl{E['void g() const { cout << \" C.g']}")),
    P("קודם המספר. <code>b(10)</code> מעביר 10 לבנאי של <code>A</code>, ולכן <code>b.a</code> הוא 10.",
      say=f"קודם המספר. {L['b']} עם עשר מעביר עשר לבנאי של {L['a']}, ולכן השדה של {L['b']} הוא עשר.",
      do=hide(f"e-hl{E['B(int i)']}", f"e-hl{E['void f() const { cout << \" C.f']}", f"e-hl{E['void g() const { cout << \" C.g']}")
      + show(f"e-hl{E['B b(10);']}", f"e-t{E['B b(10);']}")),
    P("ל<code>C</code> אין בנאי, אז נקרא הבנאי הריק של <code>A</code>, שמאפס את <code>a</code>. הסכום 10.",
      say=f"ל{L['c']} אין בנאי, אז נקרא הבנאי הריק של {L['a']}, שמאפס את השדה. הסכום עשר.",
      do=hide(f"e-hl{E['B b(10);']}") + show(f"e-hl{E['C c;']}", f"e-t{E['C c;']}", f"e-hl{E['A() { a = 0; }']}")),
    P("עכשיו <code>t(&c)</code>: מצביע מוצהר <code>A*</code>, והאובייקט האמיתי הוא <code>C</code>.",
      say=f"עכשיו הקריאה לטִי עם הכתובת של {L['c']}: מצביע מוצהר {L['a']} כוכבית, והאובייקט האמיתי הוא {L['c']}.",
      do=hide(f"e-hl{E['C c;']}", f"e-hl{E['A() { a = 0; }']}") + show(f"e-hl{E['t(&c);']}", f"e-hl{E['void t(A* p)']}")),
    P("<code>f</code> וירטואלית: מתחילים מ<code>C</code>, ויש לה גרסה. <code>C.f</code>.",
      say=f"{L['f']} וירטואלית: מתחילים מ{L['c']}, ויש לה גרסה. {L['c']} נקודה {L['f']}.", do=show("e1-c")),
    P("<code>g</code> לא וירטואלית, אז הטיפוס המוצהר <code>A*</code> קובע: <code>A.g</code>, למרות ש<code>C</code> כתבה גרסה.",
      say=f"{L['g']} לא וירטואלית, אז הטיפוס המוצהר קובע: {L['a']} נקודה {L['g']}, למרות ש{L['c']} כתבה גרסה.",
      do=show(f"e-t{E['void t(A* p)']}")),
    P("הפלט: 10, אחריו <code>C.f</code>, ואחריו <code>A.g</code>.",
      say=f"הפלט: עשר, אחריו {L['c']} נקודה {L['f']}, ואחריו {L['a']} נקודה {L['g']}.",
      do=hide(f"e-hl{E['t(&c);']}", f"e-hl{E['void t(A* p)']}") + show("q-ok-a"), hold=0.3),
    P("שתי התשובות עם <code>C.g</code> מתייחסות ל<code>g</code> כאילו היא וירטואלית.",
      say=f"שתי התשובות עם {L['c']} נקודה {L['g']} מתייחסות ל{L['g']} כאילו היא וירטואלית.", do=show("q-x-b", "q-x-c")),
    P("והמספר המוזר מניח ש<code>a</code> של <code>c</code> לא אותחל, אבל הבנאי של <code>A</code> מאפס אותו.",
      say=f"והמספר המוזר מניח שהשדה של {L['c']} לא אותחל, אבל הבנאי של {L['a']} מאפס אותו.", do=show("q-x-d"),
      hold=0.5),
], stage=f'<div class="cx-stack">{code_ex}</div>',
   panel=f'<div class="qstem"><span class="qid">{Q["id"]}</span>מה מדפיסה התכנית הבאה?</div>'
         + st.options("q", OPTS)
         + st.card("e1-c", "rule", "🔑 <code>f</code>: מ-<code>C</code> למעלה. <code>g</code>: לפי <code>A*</code>."))

recap = Scene("recap", "סיכום", [
    P("לסיכום: פונקציה שהוגדרה וירטואלית נשארת וירטואלית בכל הדורות שאחרי.", do=show("r-1")),
    P("כדי למצוא את הגרסה, מתחילים מהטיפוס האמיתי ועולים למעלה עד הגרסה הראשונה שנכתבה.", do=show("r-2")),
    P("ומתוך דריסה, שם מלא של האב מפעיל את הגרסה שלו, בלי בחירה בזמן ריצה.", do=show("r-3")),
    P("בלי השם המלא, הקריאה חוזרת אל הדריסה עצמה. נתראה ברמה הבאה.", do=show("r-4"), hold=0.6),
], stage=f'<div class="cx-stack">{vt.chain("rc", [("Animal", "virtual void hi()"), ("Dog", ""), ("Puppy", "void hi()")], size=32)}</div>',
   panel=st.card("r-1", "rule", "🔑 וירטואלית פעם אחת, וירטואלית לתמיד")
         + st.card("r-2", "rule", "🔑 מהטיפוס האמיתי למעלה, עד הגרסה הראשונה")
         + st.card("r-3", "ex", "<code>Base::f()</code> מתוך דריסה: הגרסה של האב")
         + st.card("r-4", "trap", "⚠️ <code>f()</code> בלי שם מלא בתוך הדריסה קוראת לעצמה"))

VIDEO = Video("V02", "virtual", "דריסה לאורך הירושה", [title, idea, ex1, ex2, exam, recap],
              bank={"23B-B-Q10": "a"})
