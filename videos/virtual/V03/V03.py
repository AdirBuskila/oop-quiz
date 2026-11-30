# -*- coding: utf-8 -*-
"""V03 · ערך, הפניה, מצביע וחיתוך — video script (build: tools/video/vid.py V03).

Source: courses/virtual/C03.js (lesson + goal). Exam anchor: 25B-A-Q16 (g(A& x) called with *x where x is an A* to a
B, with *y and with a B object: BBB), which no guided quiz uses. Its content twin check: the boss item 19A-B-Q5 (and
its twin 19A-C-Q18) passes BY VALUE (g(A a): A); this one passes by reference, a different program and answer.
Avoided on purpose: the C03 quiz programs (g(A&)/h(A*)/k(A) on one B; vector<A> vs vector<A*>; fields x/y with
A a = b and A& r; make() returning A by value; a = b then a pointer), the other virtual-course quizzes and the boss.
Worked examples use new classes Pet / Cat (Cat adds a field `lives`): one Cat stored three ways (reference, pointer,
copy), then a plain array of Pet values next to an array of Pet pointers.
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


CLASSES = """struct Pet {
    virtual string sound() { return "?"; }
};
struct Cat : Pet {
    int lives = 9;
    string sound() { return "Meow"; }
};
"""
# ---------------------------------------------------------------- programs (verified)
MAIN1 = """int main() {
    Cat c;
    Pet& r = c;
    Pet* p = &c;
    Pet v = c;
    cout << r.sound() << " " << p->sound() << " " << v.sound();
}"""
SRC1 = CLASSES + MAIN1
OUT1 = cx.run(SRC1).split()
assert OUT1 == ["Meow", "Meow", "?"]
# the copy is a Pet and nothing more: it has no `lives` (does not compile), and it is as small as a plain Pet
assert not cx.compiles(SRC1.replace('<< v.sound();', '<< v.lives;'))
assert cx.run(CLASSES + "int main() { Cat c; Pet v = c; cout << (sizeof(v) == sizeof(Pet)) << (sizeof(Cat) > sizeof(Pet)); }") == "11"
# r and p are the very same object c: changing c.lives is seen through them
assert cx.run(CLASSES + "int main() { Cat c; Pet& r = c; c.lives = 3; cout << (&r == &c) << ((Cat&)r).lives; }") == "13"
L1 = {k: ln(SRC1, k) for k in ("Pet& r = c;", "Pet* p = &c;", "Pet v = c;", "cout <<")}

MAIN2 = """int main() {
    Cat c;
    Pet zoo[2] = { Pet(), c };
    Pet* ptrs[2] = { new Pet, &c };
    for (int i = 0; i < 2; i++)
        cout << zoo[i].sound() << " ";
    for (int i = 0; i < 2; i++)
        cout << ptrs[i]->sound() << " ";
}"""
SRC2 = CLASSES + MAIN2
OUT2 = cx.run(SRC2).split()
assert OUT2 == ["?", "?", "?", "Meow"]
L2 = {k: ln(SRC2, k) for k in ("Pet zoo[2]", "Pet* ptrs[2]", "zoo[i].sound()", "ptrs[i]->sound()")}

# exam 25B-A-Q16
Q = BANK["25B-A-Q16"]
EXQ = re.search(r"```cpp\n(.*?)\n```", Q["question"], re.S).group(1)
EX = """class A {
public:
   virtual void f() { cout << "A"; }
};
class B : public A {
public:
   void f() { cout << "B"; }
};
void g(A& x) { x.f(); }
int main() {
   A *x = new B;
   B *y = new B;
   B z;
   g(*x);
   g(*y);
   g(z);
   return 0;
}"""
assert cx.run(EXQ) == cx.run(EX) == "BBB"                    # the compact copy on screen prints what the exam prints
assert Q["correctId"] == "c" and {o["id"]: o["value"] for o in Q["options"]}["c"] == "BBB"
# the trap: only a copy slices. With g(A x) the same three calls print AAA
assert cx.run(EX.replace("void g(A& x)", "void g(A x)")) == "AAA"
OPTS = [(o["id"], f'<code>{o["value"]}</code>' if o["value"].isalpha() and o["value"].isascii() else o["value"])
        for o in Q["options"]]
E = {k: ln(EX, k) for k in ("virtual void f()", "void g(A& x)", "A *x = new B;", "B *y", "B z;", "g(*x);", "g(*y);", "g(z);")}

# ---------------------------------------------------------------- stage pieces
code1 = cx.code("a", SRC1, size=25, tags={L1["Pet& r = c;"]: ("אותו אובייקט", "ok"), L1["Pet* p = &c;"]: ("אותו אובייקט", "ok"),
                                          L1["Pet v = c;"]: ("עותק חדש", "bad")})
out1 = cx.outstrip("ao", OUT1)
obj_c = vt.obj("oc", "c", [("Pet", "base"), ("Cat: lives, sound", "derived")])
obj_v = vt.obj("ov", "v", [("Pet", "base"), ("Cat: lives, sound", "lost")])
code2 = cx.code("b", SRC2, size=24)
out2 = cx.outstrip("bo", OUT2)
code_ex = cx.code("e", EX, size=26, tags={E["g(*x);"]: ("B", "ok"), E["g(*y);"]: ("B", "ok"), E["g(z);"]: ("B", "ok")})
Y, N = '<span class="yes">האמיתי</span>', '<span class="no">המוצהר</span>'
tbl = vt.table("ti", ["צורה", "דוגמה", "נבחרת"], [
    ["הפניה", "<code>Pet&amp; r = c;</code>", Y],
    ["מצביע", "<code>Pet* p = &amp;c;</code>", Y],
    ["ערך", "<code>Pet v = c;</code>", N],
], shown=(0, 1), code_cols=(), size=28)

PET, CAT, SOUND, MEOW, ZOO, PTRS, LIVES = "פֶּט", "קֶט", "סָאוּנְד", "מְיָאוּ", "זוּ", "פּוֹיְנְטֶרְס", "לַייבְז"


# ---------------------------------------------------------------- scenes
title = Scene("title", "", [
    P("בסרטון הזה נלמד מתי פונקציה וירטואלית עדיין רואה את האובייקט האמיתי, ומתי הוא כבר נעלם."),
    P("ההבדל הוא בין הפניה, מצביע, ועותק לפי ערך. לעותק כזה קוראים **חיתוך**."),
    P("ובסוף נפתור שאלה אמיתית ממבחן, עם מלכודת כוכבית קטנה.", hold=0.4),
], stage='<div class="kicker">V03 · פונקציות וירטואליות ופולימורפיזם</div><h1>ערך, הפניה, מצביע וחיתוך</h1>'
         '<p>לזהות מתי אובייקט נחתך לטיפוס האב ומתי הטיפוס האמיתי נשמר.</p>', layout="title")

idea = Scene("idea", "הרעיון", [
    P("יש שלוש דרכים להחזיק חתול במשתנה מטיפוס האב: הפניה, מצביע, או עותק.", do=show("ti")),
    P("הפניה ומצביע לא יוצרים אובייקט חדש. הם רק שם נוסף, או כתובת, של אותו חתול.",
      do=show("ti-0-2", "ti-1-2")),
    P("לכן קריאה וירטואלית דרכם מגיעה לאובייקט האמיתי.", do=show("i-c1"), hold=0.2),
    P("אבל עותק לפי ערך הוא אובייקט **חדש**, ומשתנה מטיפוס <code>Pet</code> יכול להכיל רק <code>Pet</code>.",
      say=f"אבל עותק לפי ערך הוא אובייקט חדש, ומשתנה מטיפוס {PET} יכול להכיל רק {PET}.", do=show("ti-2-2")),
    P("אז מעתיקים רק את החלק של האב, וכל השאר נחתך: השדות של החתול, וגם הגרסאות שלו.", do=show("i-c2"), hold=0.4),
], stage=f'<div class="cx-stack">{tbl}</div>',
   panel=st.card("i-c1", "rule", "🔑 הפניה ומצביע: אותו אובייקט, הטיפוס האמיתי נשמר")
         + st.card("i-c2", "trap", "⚠️ ערך: אובייקט חדש מטיפוס האב. זה החיתוך."))

ex1 = Scene("ex1", "שלוש דרכים להחזיק חתול", [
    P("<code>Cat</code> יורשת מ<code>Pet</code>, מוסיפה שדה <code>lives</code>, ודורסת את <code>sound</code> הוירטואלית.",
      say=f"{CAT} יורשת מ{PET}, מוסיפה שדה בשם {LIVES}, ודורסת את {SOUND} הוירטואלית.", do=show("a", "ao", "oc")),
    P("<code>r</code> היא הפניה ל<code>c</code>: אותו אובייקט בדיוק, רק עם שם נוסף.",
      say=f"{L['r']} היא הפניה ל{L['c']}: אותו אובייקט בדיוק, רק עם שם נוסף.",
      do=show(f"a-hl{L1['Pet& r = c;']}", f"a-t{L1['Pet& r = c;']}")),
    P("<code>p</code> מחזיק את הכתובת של <code>c</code>. גם הוא מגיע לאותו אובייקט.",
      say=f"{L['p']} מחזיק את הכתובת של {L['c']}. גם הוא מגיע לאותו אובייקט.",
      do=hide(f"a-hl{L1['Pet& r = c;']}") + show(f"a-hl{L1['Pet* p = &c;']}", f"a-t{L1['Pet* p = &c;']}")),
    P("אבל <code>Pet v = c;</code> בונה משתנה חדש מטיפוס <code>Pet</code>, ומעתיק לתוכו מ<code>c</code>.",
      say=f"אבל השורה {PET} {L['v']} שווה {L['c']} בונה משתנה חדש מטיפוס {PET}, ומעתיקה לתוכו מ{L['c']}.",
      do=hide(f"a-hl{L1['Pet* p = &c;']}") + show(f"a-hl{L1['Pet v = c;']}", f"a-t{L1['Pet v = c;']}", "ov")),
    P("ב<code>v</code> יש מקום רק לחלק של <code>Pet</code>. השדה <code>lives</code> נשאר בחוץ, והעותק הוא חיה רגילה.",
      say=f"ב{L['v']} יש מקום רק לחלק של {PET}. השדה {LIVES} נשאר בחוץ, והעותק הוא חיה רגילה.",
      do=show("a1-c"), hold=0.3),
    P("עכשיו ההדפסה: <code>r.sound()</code> ו-<code>p->sound()</code> מגיעות לחתול. פעמיים <code>Meow</code>.",
      say=f"עכשיו ההדפסה: {SOUND} דרך {L['r']} ודרך {L['p']} מגיעה לחתול. פעמיים {MEOW}.",
      do=hide(f"a-hl{L1['Pet v = c;']}") + show(f"a-hl{L1['cout <<']}", "ao-o0", "ao-o1")),
    P("ו-<code>v.sound()</code> היא קריאה על אובייקט <code>Pet</code>, ולכן מודפס סימן שאלה.",
      say=f"ו{SOUND} על {L['v']} היא קריאה על אובייקט {PET}, ולכן מודפס סימן שאלה.", do=show("ao-o2")),
    P("החיתוך קרה ברגע ההעתקה. אחריו כבר אין שום חתול, שהוירטואליות תוכל למצוא.", hold=0.4),
], stage=f'<div class="cx-stack">{code1}{out1}</div>',
   panel=f'<div class="vt-row">{obj_c}{obj_v}</div>'
         + st.card("a1-c", "trap", "⚠️ <code>Pet v = c;</code> מעתיקה רק את החלק של <code>Pet</code>"))

ex2 = Scene("ex2", "מערך של ערכים", [
    P("אותו דבר קורה במערך. <code>zoo</code> הוא מערך של <code>Pet</code>, כלומר של עותקים.",
      say=f"אותו דבר קורה במערך. {ZOO} הוא מערך של {PET}, כלומר של עותקים.", do=show("b", "bo", f"b-hl{L2['Pet zoo[2]']}")),
    P("כשמכניסים אליו את <code>c</code>, הוא מועתק ונחתך, בדיוק כמו <code>v</code> קודם.",
      say=f"כשמכניסים אליו את {L['c']}, הוא מועתק ונחתך, בדיוק כמו {L['v']} קודם.", do=show("b1-c")),
    P("<code>ptrs</code> הוא מערך של מצביעים. בתא השני יש הכתובת של <code>c</code> עצמו.",
      say=f"{PTRS} הוא מערך של מצביעים. בתא השני יש הכתובת של {L['c']} עצמו.",
      do=hide(f"b-hl{L2['Pet zoo[2]']}") + show(f"b-hl{L2['Pet* ptrs[2]']}")),
    P("הלולאה הראשונה עוברת על העותקים: שני אובייקטי <code>Pet</code>, ושני סימני שאלה.",
      say=f"הלולאה הראשונה עוברת על העותקים: שני אובייקטים מטיפוס {PET}, ושני סימני שאלה.",
      do=hide(f"b-hl{L2['Pet* ptrs[2]']}") + show(f"b-hl{L2['zoo[i].sound()']}", "bo-o0", "bo-o1")),
    P("הלולאה השנייה עוברת דרך מצביעים: בתא הראשון <code>Pet</code> אמיתי, ובשני החתול. סימן שאלה, ואז <code>Meow</code>.",
      say=f"הלולאה השנייה עוברת דרך מצביעים: בתא הראשון {PET} אמיתי, ובשני החתול. סימן שאלה, ואז {MEOW}.",
      do=hide(f"b-hl{L2['zoo[i].sound()']}") + show(f"b-hl{L2['ptrs[i]->sound()']}", "bo-o2", "bo-o3")),
    P("לכן אוסף של חיות מסוגים שונים שומרים כמערך של מצביעים, לא של ערכים.",
      do=hide(f"b-hl{L2['ptrs[i]->sound()']}") + show("b2-c"), hold=0.4),
], stage=f'<div class="cx-stack">{code2}{out2}</div>',
   panel=st.card("b1-c", "trap", "⚠️ מערך של <code>Pet</code>: כל תא הוא עותק חתוך")
         + st.card("b2-c", "rule", "🔑 אוסף פולימורפי = אוסף של מצביעים"))

exam = Scene("exam", "שאלה ממבחן", [
    P("שאלה ממבחן: מה מדפיסה התכנית? הקוד כאן בלי השורות הריקות, אבל זהה לקוד שבמבחן.", do=show("e")),
    P("<code>f</code> וירטואלית ב-<code>A</code>, ו-<code>g</code> מקבלת **הפניה** ל-<code>A</code>.",
      say=f"{L['f']} וירטואלית ב{L['a']}, ו{L['g']} מקבלת הפניה ל{L['a']}.",
      do=show(f"e-hl{E['virtual void f()']}", f"e-hl{E['void g(A& x)']}")),
    P("כלומר בתוך <code>g</code> אין העתקה. <code>x</code> הוא שם נוסף לאובייקט שהעבירו.",
      say=f"כלומר בתוך {L['g']} אין העתקה. הפרמטר הוא שם נוסף לאובייקט שהעבירו.", do=show("e1-c")),
    P("הקריאה הראשונה היא המלכודת: <code>g(*x)</code>, כש-<code>x</code> מוצהר <code>A*</code>.",
      say=f"הקריאה הראשונה היא המלכודת: {L['g']} עם כוכבית {L['x']}, כש{L['x']} מוצהר {L['a']} כוכבית.",
      do=hide(f"e-hl{E['virtual void f()']}", f"e-hl{E['void g(A& x)']}") + show(f"e-hl{E['g(*x);']}", f"e-hl{E['A *x = new B;']}")),
    P("קל לחשוב שהכוכבית מוציאה מכאן <code>A</code>. אבל <code>*x</code> הוא האובייקט עצמו, שנבנה כ-<code>B</code>.",
      say=f"קל לחשוב שהכוכבית מוציאה מכאן {L['a']}. אבל כוכבית {L['x']} היא האובייקט עצמו, שנבנה כ{L['b']}.",
      do=show("e2-c")),
    P("וההפניה נקשרת אליו בלי העתקה, ולכן לא קורה חיתוך. מודפס <code>B</code>.",
      say=f"וההפניה נקשרת אליו בלי העתקה, ולכן לא קורה חיתוך. מודפס {L['b']}.", do=show(f"e-t{E['g(*x);']}")),
    P("<code>g(*y)</code> ו-<code>g(z)</code>: שוב אובייקט <code>B</code> דרך הפניה. עוד שני <code>B</code>.",
      say=f"{L['g']} עם כוכבית {L['y']}, ו{L['g']} עם {L['z']}: שוב אובייקט {L['b']} דרך הפניה. עוד שני {L['b']}.",
      do=hide(f"e-hl{E['g(*x);']}", f"e-hl{E['A *x = new B;']}") + show(f"e-hl{E['g(*y);']}", f"e-hl{E['g(z);']}",
                                                                         f"e-t{E['g(*y);']}", f"e-t{E['g(z);']}")),
    P("הפלט: <code>BBB</code>.", say=f"הפלט: {L['b']}, {L['b']}, {L['b']}.",
      do=hide(f"e-hl{E['g(*y);']}", f"e-hl{E['g(z);']}") + show("q-ok-c"), hold=0.3),
    P("התשובות עם <code>A</code> מניחות שהיה חיתוך. זה היה נכון רק אם <code>g</code> הייתה מקבלת <code>A</code> לפי ערך.",
      say=f"התשובות עם {L['a']} מניחות שהיה חיתוך. זה היה נכון רק אם {L['g']} הייתה מקבלת {L['a']} לפי ערך.",
      do=show("q-x-a", "q-x-b")),
    P("והתכנית מתקמפלת: בעיני הקומפיילר, הטיפוס של <code>*x</code> הוא <code>A</code>, בדיוק מה ש-<code>g</code> מבקשת.",
      say=f"והתכנית מתקמפלת: בעיני הקומפיילר, הטיפוס של כוכבית {L['x']} הוא {L['a']}, בדיוק מה ש{L['g']} מבקשת.",
      do=show("q-x-d"), hold=0.5),
], stage=f'<div class="cx-stack">{code_ex}</div>',
   panel=f'<div class="qstem"><span class="qid">{Q["id"]}</span>מה מדפיסה התכנית הבאה?</div>'
         + st.options("q", OPTS)
         + st.card("e1-c", "rule", "🔑 <code>A&amp;</code>: בלי העתקה, בלי חיתוך")
         + st.card("e2-c", "trap", "⚠️ <code>*x</code> הוא האובייקט עצמו, לא עותק"))

recap = Scene("recap", "סיכום", [
    P("לסיכום: הפניה ומצביע הם עוד דרך להגיע לאותו אובייקט, ולכן הטיפוס האמיתי נשמר.", do=show("r-1")),
    P("עותק לפי ערך הוא אובייקט חדש מטיפוס האב. כל מה שהנגזרת הוסיפה נחתך.", do=show("r-2")),
    P("זה קורה במשתנה, בפרמטר לפי ערך, ובמערך של ערכים.", do=show("r-3")),
    P("ופעולת הכוכבית לא מעתיקה כלום. רק העתקה חותכת. נתראה ברמה הבאה.", do=show("r-4"), hold=0.6),
], stage=f'<div class="vt-row">{vt.obj("rc", "c", [("Pet", "base"), ("Cat: lives, sound", "derived")], hidden=False)}'
         f'{vt.obj("rv", "v", [("Pet", "base"), ("Cat: lives, sound", "lost")], hidden=False)}</div>',
   panel=st.card("r-1", "rule", "🔑 הפניה ומצביע: הטיפוס האמיתי")
         + st.card("r-2", "rule", "🔑 ערך: עותק חתוך מטיפוס האב")
         + st.card("r-3", "trap", "⚠️ משתנה, פרמטר לפי ערך, מערך של ערכים")
         + st.card("r-4", "ex", "<code>*p</code> לא מעתיק: רק העתקה חותכת"))

VIDEO = Video("V03", "virtual", "ערך, הפניה, מצביע וחיתוך", [title, idea, ex1, ex2, exam, recap],
              bank={"25B-A-Q16": "c"})
