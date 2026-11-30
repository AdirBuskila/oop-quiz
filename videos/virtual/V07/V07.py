# -*- coding: utf-8 -*-
"""V07 · מבחן גמר: וירטואליות ופולימורפיזם — boss walkthrough (build: tools/video/vid.py V07).

Source: courses/virtual/C07.js (boss: the four questions per call). Three exam questions that no guided quiz uses
(the boss quiz itself is 19A-B-Q5, 24B-A-Q1, 20B-A-Q15, 25S-A-Q3, 21B-B-Q20, 24B-B-Q8 and is never solved here):
  22B-A-Q2  B with virtual p() and plain q(), D overriding both, five objects/pointers: the ten-line table.
  24B-B-Q7  Widget/Gadget/Gizmo: which deletions of `virtual` keep the output 1 2 3 (only the two derived ones).
  25B-B-Q8  Base/Derived with a plain print() through a Base&, with construction and destruction around it.
Changed from the plan on purpose: 19A-B-Q9 (DDD) is replaced by 25B-B-Q8, because 19A-B-Q9 uses `void main` while
one of its options is "does not compile" (standard C++ rejects void main; the exam key ignores it).
Twin check: none of the three repeats a boss program (19A-C-Q18 = 19A-B-Q5 is avoided; 23B-B-Q10, 24B-B-Q10,
25B-A-Q16, 22B-B-Q8, 22B-A-Q11 are solved in V01-V06).
The long programs are shown compacted (definitions moved inline, blank lines dropped); each compact copy is compiled
and must print exactly what the exam program prints. Every output comes from clang++ (cached in videos/cpp_cache/).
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


def exam_src(qid):
    return re.search(r"```cpp\n(.*?)\n```", BANK[qid]["question"], re.S).group(1)


# ---------------------------------------------------------------- Q1: 22B-A-Q2 (verified)
Q1 = BANK["22B-A-Q2"]
EX1 = """class B { public:
    virtual void p() const { cout << "B::p\\n"; }
    void q() const { cout << "B::q\\n"; }
};
class D : public B { public:
    virtual void p() const { cout << "D::p\\n"; }
    void q() const { cout << "D::q\\n"; }
};
int main() {
    B b;  D d;
    B* pb = new B;
    B* pd = new D;
    D* pd2 = new D;
    b.p(); b.q();
    d.p(); d.q();
    pb->p(); pb->q();
    pd->p(); pd->q();
    pd2->p(); pd2->q();
}"""
OUT1 = cx.run(EX1).split()
assert cx.run(exam_src("22B-A-Q2")).split() == OUT1
O1 = {o["id"]: o["value"] for o in Q1["options"]}
assert Q1["correctId"] == "c" and O1["c"].strip("`\n").split() == OUT1
assert OUT1 == ["B::p", "B::q", "D::p", "D::q", "B::p", "B::q", "D::p", "B::q", "D::p", "D::q"]
OPTS1 = [(i, h) for i, h in [("a", O1["a"]), ("b", O1["b"]),
                             ("c", "<code>" + " ".join(OUT1[:5]) + "<br>" + " ".join(OUT1[5:]) + "</code>")]]
CALL = ["b.", "d.", "pb->", "pd->", "pd2->"]
LQ1 = {c: ln(EX1, c + "p();") for c in CALL}
Y, N = '<span class="yes">כן</span>', '<span class="no">לא</span>'
tbl1 = vt.table("t1", ["קריאה", "מוצהר", "אמיתי", "<code>p()</code>", "<code>q()</code>"], [
    ["b", "<code>B</code>", "<code>B</code>", "B::p", "B::q"],
    ["d", "<code>D</code>", "<code>D</code>", "D::p", "D::q"],
    ["pb", "<code>B*</code>", "<code>B</code>", "B::p", "B::q"],
    ["pd", "<code>B*</code>", "<code>D</code>", "D::p", "B::q"],
    ["pd2", "<code>D*</code>", "<code>D</code>", "D::p", "D::q"],
], code_cols=(0, 3, 4), size=26)
assert [r for r in zip(OUT1[0::2], OUT1[1::2])] == [("B::p", "B::q"), ("D::p", "D::q"), ("B::p", "B::q"),
                                                     ("D::p", "B::q"), ("D::p", "D::q")]

# ---------------------------------------------------------------- Q2: 24B-B-Q7 (verified)
Q2 = BANK["24B-B-Q7"]
EX2 = exam_src("24B-B-Q7")
EX2S = "\n".join(s for s in EX2.replace("        ", "    ").replace("std::", "").split("\n") if s.strip())
EX2S = EX2S.replace(" {\npublic:", " { public:").replace(
    'void do_it(Widget* w) {\n    cout << w->f() << " ";\n}', 'void do_it(Widget* w) { cout << w->f() << " "; }')
assert cx.run(EX2) == cx.run(EX2S) == "1 2 3"
TAGS = ["virtual int f() { return 1; }   // 1-st", "virtual int f() { return 2; }   // 2-nd",
        "virtual int f() { return 3; }   // 3-rd"]
assert all(t in EX2S for t in TAGS)


def drop(src, which):
    for k in which:
        src = src.replace(TAGS[k], TAGS[k].replace("virtual ", ""))
    return src


R_FIRST, R_TWO, R_ALL = cx.run(drop(EX2S, [0])), cx.run(drop(EX2S, [1, 2])), cx.run(drop(EX2S, [0, 1, 2]))
assert (R_FIRST, R_TWO, R_ALL) == ("1 1 1", "1 2 3", "1 1 1")
assert Q2["correctId"] == "b"
OPTS2 = [("a", "מחיקה בשורה <code>1-st</code> בלבד"), ("b", "מחיקה בשורות <code>2-nd</code> ו-<code>3-rd</code>"),
         ("c", "מחיקה בשלוש השורות"), ("d", "אף אחד מהמשפטים לא נכון")]
assert [o["id"] for o in Q2["options"]] == [i for i, _ in OPTS2]
assert "1-st" in Q2["options"][0]["value"] and "2-nd" in Q2["options"][1]["value"] and "3-rd" in Q2["options"][1]["value"]
L2 = {k: ln(EX2S, k) for k in ("// 1-st", "// 2-nd", "// 3-rd", "w->f()")}

# ---------------------------------------------------------------- Q3: 25B-B-Q8 (verified)
Q3 = BANK["25B-B-Q8"]
EX3 = """class Base {
public:
   Base() { cout << "Base constructor\\n"; }
   ~Base() { cout << "Base destructor\\n"; }
   void print() { cout << "Base::print\\n"; }
};
class Derived : public Base {
public:
   Derived() { cout << "Derived constructor\\n"; }
   ~Derived() { cout << "Derived destructor\\n"; }
   void print() { cout << "Derived::print\\n"; }
};
void callPrint(Base &b) {
   b.print();
}
int main() {
   Derived d;
   callPrint(d);
   return 0;
}"""
OUT3 = [s for s in cx._result(EX3)["out"].split("\n") if s]
assert cx.run(exam_src("25B-B-Q8")) == cx.run(EX3)
assert OUT3 == ["Base constructor", "Derived constructor", "Base::print", "Derived destructor", "Base destructor"]
O3 = {o["id"]: o["value"].split("\n") for o in Q3["options"]}
assert Q3["correctId"] == "d" and O3["d"] == OUT3
assert O3["a"][2] == "Derived::print" and O3["c"] == OUT3[:3] + ["Base destructor"] and len(O3["b"]) == 6
BR = {"Base constructor": "+Base", "Derived constructor": "+Derived", "Base destructor": "~Base",
      "Derived destructor": "~Derived"}
OPTS3 = [(i, "<code>" + " ".join(BR.get(s, s) for s in O3[i]) + "</code>") for i in "abcd"]
L3 = {k: ln(EX3, k) for k in ("void print() { cout << \"Base::print", "b.print();", "Derived d;", "callPrint(d);")}

# ---------------------------------------------------------------- stage pieces
code1 = cx.code("a", EX1, size=24)
code2 = cx.code("b", EX2S, size=22)
assert len(EX2S.split("\n")) <= 22, len(EX2S.split("\n"))
code3 = cx.code("c", EX3, size=22, tags={L3["Derived d;"]: ("בנאי Base, ואז Derived", "ctor"), L3["b.print();"]: ("Base::print", "none")})
out3 = cx.outstrip("co", ["+Base", "+Derived", "Base::print", "~Derived", "~Base"])
res2 = vt.table("t2", ["מוחקים <code>virtual</code> ב-", "פלט"], [
    ["1-st", R_FIRST], ["2-nd, 3-rd", R_TWO], ["1-st, 2-nd, 3-rd", R_ALL]], shown=(0,), code_cols=(0, 1), size=26)

PB, PD, PD2 = f"{L['p']} {L['b']}", f"{L['p']} {L['d']}", f"{L['p']} {L['d']} שתיים"
WID, GAD, GIZ = "וִוידְגֶ'ט", "גַאדְגֶ'ט", "גִיזְמוֹ"
BASE, DER, PRINT = "בֵּייס", "דֶרַייבְד", "פְּרִינְט"


def cells(pfx, i, *js):
    return show(*[f"{pfx}-{i}-{j}" for j in js])


# ---------------------------------------------------------------- scenes
title = Scene("title", "", [
    P("מבחן הגמר של הנושא: שלוש שאלות אמיתיות מהמבחנים על פונקציות וירטואליות."),
    P("בכל קריאה נשאל את אותן שאלות: מה הטיפוס המוצהר, מה האובייקט האמיתי, והאם הפונקציה וירטואלית."),
    P("נפתור כל שאלה עד הסוף, עם המלכודת שלה.", hold=0.4),
], stage='<div class="kicker">V07 · פונקציות וירטואליות ופולימורפיזם</div><h1>מבחן גמר: וירטואליות ופולימורפיזם</h1>'
         '<p>לפתור שאלות אמיתיות מהמבחנים על פונקציות וירטואליות.</p>', layout="title")

method = Scene("method", "השיטה", [
    P("לפני השאלות, השיטה. לכל קריאה עוברים על ארבע שאלות, לפי הסדר.", do=show("m-1")),
    P("אחת: מה הטיפוס המוצהר, ומה האובייקט האמיתי.", do=show("m-2")),
    P("שתיים: יש שם מלא, או אובייקט לפי ערך? אז הטיפוס המוצהר קובע.", do=show("m-3")),
    P("שלוש: הפונקציה וירטואלית במחלקה המוצהרת? אם כן, מתחילים מהאובייקט האמיתי ועולים עד הגרסה הראשונה.",
      do=show("m-4")),
    P("וארבע: החתימות באמת זהות? אחרת אין דריסה בכלל.", do=show("m-5"), hold=0.4),
], stage=f'<div class="cx-stack">{st.card("m-1", "rule", "🔑 לכל קריאה: ארבע שאלות")}</div>',
   panel=st.card("m-2", "ex", "1. מוצהר? אמיתי?")
         + st.card("m-3", "ex", "2. שם מלא או ערך? המוצהר.")
         + st.card("m-4", "ex", "3. <code>virtual</code>? מהאמיתי למעלה.")
         + st.card("m-5", "ex", "4. חתימה זהה? אחרת אין דריסה."))

q1 = Scene("q1", "שאלה ראשונה", [
    P("שאלה ראשונה: מה מדפיסה התכנית? הקוד מסודר כאן בצפיפות, וההגדרות הוכנסו לתוך המחלקות. הפלט זהה.", do=show("a")),
    P("ב-<code>B</code>, הפונקציה <code>p</code> וירטואלית, ו-<code>q</code> לא. <code>D</code> כותבת את שתיהן.",
      say=f"ב{L['b']}, הפונקציה {L['p']} וירטואלית, ו{L['q']} לא. {L['d']} כותבת את שתיהן.", do=show("t1")),
    P("לכן לכל משתנה מספיק לדעת שני דברים: את האובייקט האמיתי בשביל <code>p</code>, ואת הטיפוס המוצהר בשביל <code>q</code>.",
      say=f"לכן לכל משתנה מספיק לדעת שני דברים: את האובייקט האמיתי בשביל {L['p']}, ואת הטיפוס המוצהר בשביל {L['q']}.",
      hold=0.2),
    P("<code>b</code> ו-<code>d</code> הם אובייקטים, בלי מצביע. כל אחד מקבל את הגרסאות שלו.",
      say=f"{L['b']} ו{L['d']} הם אובייקטים, בלי מצביע. כל אחד מקבל את הגרסאות שלו.",
      do=show(f"a-hl{LQ1['b.']}", f"a-hl{LQ1['d.']}") + cells("t1", 0, 1, 2, 3, 4) + cells("t1", 1, 1, 2, 3, 4)),
    P("<code>pb</code> מוצהר <code>B*</code> ומצביע על <code>B</code>. אין כאן הפתעה: שתי הגרסאות של <code>B</code>.",
      say=f"{PB} מוצהר {L['b']} כוכבית, ומצביע על {L['b']}. אין כאן הפתעה: שתי הגרסאות של {L['b']}.",
      do=hide(f"a-hl{LQ1['b.']}", f"a-hl{LQ1['d.']}") + show(f"a-hl{LQ1['pb->']}") + cells("t1", 2, 1, 2, 3, 4)),
    P("<code>pd</code> הוא השורה שבשבילה נכתבה השאלה: מוצהר <code>B*</code>, אבל מצביע על <code>D</code>.",
      say=f"{PD} היא השורה שבשבילה נכתבה השאלה: מוצהר {L['b']} כוכבית, אבל מצביע על {L['d']}.",
      do=hide(f"a-hl{LQ1['pb->']}") + show(f"a-hl{LQ1['pd->']}", "t1-r3") + cells("t1", 3, 1, 2)),
    P("<code>p</code> וירטואלית, אז <code>D::p</code>. <code>q</code> לא, אז <code>B::q</code>. זה הזוג המעורב היחיד.",
      say=f"{L['p']} וירטואלית, אז הגרסה של {L['d']}. {L['q']} לא, אז הגרסה של {L['b']}. זה הזוג המעורב היחיד.",
      do=cells("t1", 3, 3, 4)),
    P("<code>pd2</code> מוצהר <code>D*</code> ומצביע על <code>D</code>: שתי הגרסאות של <code>D</code>.",
      say=f"{PD2} מוצהר {L['d']} כוכבית, ומצביע על {L['d']}: שתי הגרסאות של {L['d']}.",
      do=hide(f"a-hl{LQ1['pd->']}", "t1-r3") + show(f"a-hl{LQ1['pd2->']}") + cells("t1", 4, 1, 2, 3, 4)),
    P("קוראים את הטבלה שורה אחרי שורה, וזה בדיוק הפלט בתשובה עם עשר השורות.",
      do=hide(f"a-hl{LQ1['pd2->']}", "q1-tw") + show("q1-ow", "q1o-ok-c"), hold=0.3),
    P("והתכנית מתקמפלת, ויש תשובה נכונה. לכן שתי האפשרויות האחרות נפסלות.",
      do=show("q1o-x-a", "q1o-x-b"), hold=0.5),
], stage=f'<div class="cx-stack">{code1}</div>',
   panel=f'<div class="qstem"><span class="qid">{Q1["id"]}</span>מה מדפיסה התכנית?</div>'
         + f'<div class="swap" style="--swap-h:420px"><div id="q1-tw">{tbl1}</div>'
         + f'<div id="q1-ow" class="h vt-small">{st.options("q1o", OPTS1)}</div></div>'
         )

q2 = Scene("q2", "שאלה שנייה", [
    P("שאלה שנייה. שלוש מחלקות, כל אחת עם <code>f</code> וירטואלית שמחזירה מספר אחר. הפלט: 1 2 3.",
      say=f"שאלה שנייה. שלוש מחלקות, כל אחת עם {L['f']} וירטואלית שמחזירה מספר אחר. הפלט: אחת, שתיים, שלוש.",
      do=show("b")),
    P("<code>do_it</code> קוראת ל-<code>f</code> דרך <code>Widget*</code>. השאלה: האם <code>f</code> וירטואלית באב?",
      say=f"דוּ אִיט קוראת ל{L['f']} דרך מצביע ל{WID}, ולכן הפלט תלוי בשאלה אחת: האם {L['f']} וירטואלית ב{WID}.",
      do=show(f"b-hl{L2['w->f()']}")),
    P("השאלה: מאילו שורות אפשר למחוק את המילה <code>virtual</code>, בלי שהפלט ישתנה?",
      say="השאלה: מאילו שורות אפשר למחוק את המילה וירטואלית, בלי שהפלט ישתנה?",
      do=hide(f"b-hl{L2['w->f()']}") + show("t2")),
    P("מוחקים רק בשורה הראשונה, ב-<code>Widget</code>: הפונקציה כבר לא וירטואלית באב.",
      say=f"מוחקים רק בשורה הראשונה, ב{WID}: הפונקציה כבר לא וירטואלית באב.", do=show(f"b-hl{L2['// 1-st']}")),
    P("שלוש הקריאות דרך <code>Widget*</code> נקבעות לפי הטיפוס המוצהר, ומודפס 1 1 1. הפלט השתנה.",
      say=f"שלוש הקריאות דרך מצביע ל{WID} נקבעות לפי הטיפוס המוצהר, ומודפס אחת, אחת, אחת. הפלט השתנה.",
      do=show("t2-0-1")),
    P("מוחקים בשתי הנגזרות, ומשאירים ב-<code>Widget</code>: הפונקציות עם אותה חתימה, ולכן עדיין דורסות.",
      say=f"מוחקים בשתי הנגזרות, ומשאירים ב{WID}: הפונקציות עם אותה חתימה, ולכן עדיין דורסות.",
      do=hide(f"b-hl{L2['// 1-st']}") + show(f"b-hl{L2['// 2-nd']}", f"b-hl{L2['// 3-rd']}")),
    P("וירטואלית פעם אחת, וירטואלית לתמיד. הפלט נשאר 1 2 3.",
      say="וירטואלית פעם אחת, וירטואלית לתמיד. הפלט נשאר אחת, שתיים, שלוש.", do=show("t2-1-1")),
    P("ומחיקה בשלוש השורות היא כמו המקרה הראשון: אין וירטואליות באב, ו-1 1 1.",
      say="ומחיקה בשלוש השורות היא כמו המקרה הראשון: אין וירטואליות באב, ואחת, אחת, אחת.",
      do=hide(f"b-hl{L2['// 2-nd']}", f"b-hl{L2['// 3-rd']}") + show("t2-2-1")),
    P("לכן רק המשפט על שתי השורות של הנגזרות נכון.", do=show("q2o-ok-b", "q2o-x-a", "q2o-x-c", "q2o-x-d"),
      hold=0.5),
], stage=f'<div class="cx-stack">{code2}</div>',
   panel=f'<div class="cx-stack">{res2}</div>'
         + f'<div class="qstem"><span class="qid">{Q2["id"]}</span>הפלט יישאר זהה אם נמחק את <code>virtual</code>…</div>'
         + st.options("q2o", OPTS2))

q3 = Scene("q3", "שאלה שלישית", [
    P("שאלה שלישית, שמשלבת וירטואליות עם בנייה והריסה. מה מדפיסה התכנית?", do=show("c", "co")),
    P("בונים <code>d</code>: קודם הבנאי של האב, ואחריו של הנגזרת.",
      say=f"בונים את {L['d']}: קודם הבנאי של האב, ואחריו של הנגזרת.",
      do=show(f"c-hl{L3['Derived d;']}", f"c-t{L3['Derived d;']}", "co-o0", "co-o1")),
    P("<code>callPrint</code> מקבלת הפניה ל-<code>Base</code>: מוצהר <code>Base</code>, ואמיתי <code>Derived</code>.",
      say=f"קוֹל {PRINT} מקבלת הפניה ל{BASE}: המוצהר {BASE}, והאמיתי {DER}.",
      do=hide(f"c-hl{L3['Derived d;']}") + show(f"c-hl{L3['b.print();']}")),
    P("ההפניה לא חותכת כלום, אבל זה לא משנה כאן: <code>print</code> לא וירטואלית ב-<code>Base</code>.",
      say=f"ההפניה לא חותכת כלום, אבל זה לא משנה כאן: {PRINT} לא וירטואלית ב{BASE}.",
      do=show(f"c-hl{L3['void print() { cout << \"Base::print']}")),
    P("לכן הטיפוס המוצהר קובע, ומודפס <code>Base::print</code>.",
      say=f"לכן הטיפוס המוצהר קובע, ומודפסת הגרסה של {BASE}.",
      do=show(f"c-t{L3['b.print();']}", "co-o2")),
    P("בסוף <code>main</code>, <code>d</code> יוצא מהתחום ונהרס בסדר ההפוך: הנגזרת, ואחריה האב.",
      say=f"בסוף הפונקציה הראשית, {L['d']} יוצא מהתחום ונהרס בסדר ההפוך: הנגזרת, ואחריה האב.",
      do=hide(f"c-hl{L3['b.print();']}", f"c-hl{L3['void print() { cout << \"Base::print']}") + show("co-o3", "co-o4")),
    P("ושימו לב: ההורס לא וירטואלי, אבל זה בסדר. מוחקים אובייקט רגיל, לא דרך מצביע לאב.", hold=0.3),
    P("התשובה: בנייה, <code>Base::print</code>, ושני ההורסים.",
      say=f"התשובה: בנייה, הגרסה של {BASE}, ושני ההורסים.", do=show("q3o-ok-d")),
    P("<code>Derived::print</code> שוכחת שאין <code>virtual</code>. הורס אחד בלבד, או שלושה, לא מתאימים לאובייקט אחד.",
      say=f"הגרסה של {DER} שוכחת שאין וירטואליות. הורס אחד בלבד, או שלושה, לא מתאימים לאובייקט אחד.",
      do=show("q3o-x-a", "q3o-x-b", "q3o-x-c"), hold=0.5),
], stage=f'<div class="cx-stack">{code3}{out3}</div>',
   panel=f'<div class="qstem"><span class="qid">{Q3["id"]}</span>מה מדפיסה התכנית?</div>' + f'<div class="vt-small">{st.options("q3o", OPTS3)}</div>')

recap = Scene("recap", "סיכום", [
    P("לסיכום הנושא: לכל קריאה שואלים מה מוצהר, מה אמיתי, והאם הפונקציה וירטואלית במחלקה המוצהרת.", do=show("r-1")),
    P("וירטואלית: מהאובייקט האמיתי למעלה. לא וירטואלית, שם מלא, או עותק: הטיפוס המוצהר.", do=show("r-2")),
    P("המילה וירטואלית נחוצה באב בלבד. בנגזרות היא רשות.", do=show("r-3")),
    P("ובנייה והריסה תמיד בסדרים הפוכים. בהצלחה במבחן.", do=show("r-4"), hold=0.6),
], stage=f'<div class="cx-stack">{st.card("r-1", "rule", "🔑 מוצהר · אמיתי · וירטואלית?")}</div>',
   panel=st.card("r-2", "rule", "🔑 <code>virtual</code>: האמיתי. אחרת: המוצהר.")
         + st.card("r-3", "ex", "<code>virtual</code> באב מספיקה לכל הנגזרות")
         + st.card("r-4", "ex", "בנייה: אב ← נגזרת. הריסה: נגזרת ← אב."))

VIDEO = Video("V07", "virtual", "מבחן גמר: וירטואליות ופולימורפיזם", [title, method, q1, q2, q3, recap],
              bank={"22B-A-Q2": "c", "24B-B-Q7": "b", "25B-B-Q8": "d"})
