# -*- coding: utf-8 -*-
"""V01 · וירטואלית או לא? — video script (build: tools/video/vid.py V01).

Source: courses/virtual/C01.js (lesson + goal). Exam anchor: 24B-B-Q10 (show() is not virtual; A b; B d; calls through
an A* that first points at d and then at b: AABA), which no guided quiz uses and which no boss item repeats.
Avoided on purpose: the five C01 quiz programs (A/B with p, q and b.f with and without virtual; the A* array with
virtual f and plain g; virtual only in the derived class; the "which line dispatches at run time" list), every other
virtual-course quiz, and the C07 boss items (19A-B-Q5, 24B-A-Q1, 20B-A-Q15, 25S-A-Q3, 21B-B-Q20, 24B-B-Q8).
Worked examples use new classes Pet / Cat (one virtual and one plain method, called through a pointer, a reference
and the object), and a trap: a method that only the derived class has cannot be called through a Pet* at all.
Every output and compile verdict below comes from clang++ (w_code.run / compiles, cached in videos/cpp_cache/).
"""
from vid import P, Scene, Video, show, hide, BANK
import re
import stage as st
import w_code as cx
import w_virtual as vt
from w_code import LET as L


def ln(src, needle):
    """1-based line number of the only line containing needle"""
    hits = [i + 1 for i, s in enumerate(src.split("\n")) if needle in s]
    assert len(hits) == 1, (needle, hits)
    return hits[0]


# ---------------------------------------------------------------- programs (verified)
SRC1 = """struct Pet {
    virtual void sound() { cout << "? "; }
    void name()          { cout << "Pet "; }
};
struct Cat : Pet {
    void sound() { cout << "Meow "; }
    void name()  { cout << "Cat "; }
};
int main() {
    Cat c;
    Pet* p = &c;
    Pet& r = c;
    p->sound();
    p->name();
    r.sound();
    c.name();
}"""
OUT1 = cx.run(SRC1).split()
assert OUT1 == ["Meow", "Pet", "Meow", "Cat"]
CALLS1 = ["p->sound();", "p->name();", "r.sound();", "c.name();"]
L1 = [ln(SRC1, c) for c in CALLS1]
# the reason for each verdict: drop `virtual` and the pointer/reference calls follow the declared type
assert cx.run(SRC1.replace("virtual ", "")).split() == ["?", "Pet", "?", "Cat"]
# a plain Pet object still runs Pet's own versions
assert cx.run(SRC1.replace("Cat c;", "Pet c;").replace("    c.name();\n", "")).split() == ["?", "Pet", "?"]

# trap: a method that only Cat has cannot be called through a Pet*
TRAP = """struct Pet { virtual void sound() { cout << "? "; } };
struct Cat : Pet {
    void sound() { cout << "Meow "; }
    void purr()  { cout << "Purr "; }
};
int main() {
    Cat c;
    Pet* p = &c;
    c.purr();
    p->purr();
}"""
assert not cx.compiles(TRAP)
assert any("purr" in e for e in cx.errors(TRAP))
assert cx.run(TRAP.replace("    p->purr();\n", "")) == "Purr"            # without that line it builds and runs
assert not cx.compiles(TRAP.replace("void purr()", "virtual void purr()"))   # virtual in Cat does not help
LT_OK, LT_BAD = ln(TRAP, "c.purr();"), ln(TRAP, "p->purr();")

# exam 24B-B-Q10
Q = BANK["24B-B-Q10"]
EXQ = re.search(r"```cpp\n(.*?)\n```", Q["question"], re.S).group(1)
EX = "\n".join(s for s in EXQ.split("\n") if s.strip())                # shown without the blank lines
assert cx.run(EXQ) == cx.run(EX) == "AABA"
assert "virtual" not in EX
assert Q["correctId"] == "c" and {o["id"]: o["value"] for o in Q["options"]}["c"] == "AABA"
# if show() were virtual, the pointer calls would follow the object: ABBA (the most common wrong answer)
assert cx.run(EX.replace("   void show() { cout << \"A\"; }", "   virtual void show() { cout << \"A\"; }")) == "ABBA"
# every wrong option prints B for at least one call through ptr (lines 2 and 4 of the output)
assert all("B" in (o["value"][1] + o["value"][3]) for o in Q["options"] if o["id"] != "c")
OPTS = [(o["id"], f'<code>{o["value"]}</code>') for o in Q["options"]]
E = {k: ln(EX, k) for k in ("A b;", "B d;", "A *ptr = &d;", "b.show();", "d.show();", "ptr = &b;")}
EP1, EP2 = [i + 1 for i, s in enumerate(EX.split("\n")) if s.strip() == "ptr->show();"]

# ---------------------------------------------------------------- stage pieces
IDEA = "Pet* p = &c;\np->sound();"
code_idea = cx.code("i", IDEA, numbers=False, size=44)
code1 = cx.code("a", SRC1, size=25, tags={L1[0]: ("Cat::sound", "ok"), L1[1]: ("Pet::name", "none"),
                                            L1[2]: ("Cat::sound", "ok"), L1[3]: ("Cat::name", "none")})
out1 = cx.outstrip("ao", OUT1)
Y, N = '<span class="yes">כן</span>', '<span class="no">לא</span>'
tbl1 = vt.table("tb", ["קריאה", "מוצהר", "אמיתי", "וירטואלית?", "נקראת"], [
    ["p->sound()", "<code>Pet*</code>", "<code>Cat</code>", Y, "<code>Cat</code>"],
    ["p->name()", "<code>Pet*</code>", "<code>Cat</code>", N, "<code>Pet</code>"],
    ["r.sound()", "<code>Pet&amp;</code>", "<code>Cat</code>", Y, "<code>Cat</code>"],
    ["c.name()", "<code>Cat</code>", "<code>Cat</code>", N, "<code>Cat</code>"],
], size=25)
code_trap = cx.code("b", TRAP, size=28, tags={LT_OK: ("Purr", "ok"), LT_BAD: ("שגיאת קומפילציה", "bad")})
code_ex = cx.code("e", EX, size=24, tags={E["b.show();"]: ("A", "none"), EP1: ("A", "none"),
                                          E["d.show();"]: ("B", "ok"), EP2: ("A", "none")})

PET, CAT, SOUND, NAME, MEOW = "פֶּט", "קֶט", "סָאוּנְד", "נֵיים", "מְיָאוּ"
SHOW, PTR = "שׁוֹאוּ", "פּוֹיְנְטֶר"


def row(pfx, i, prev=None):
    return (hide(f"{pfx}-r{prev}") if prev is not None else []) + show(f"{pfx}-r{i}")


def cells(pfx, i, *js):
    return show(*[f"{pfx}-{i}-{j}" for j in js])


# ---------------------------------------------------------------- scenes
title = Scene("title", "", [
    P("בסרטון הזה נלמד לקבוע, בכל קריאה דרך מצביע, איזו גרסה של הפונקציה תרוץ."),
    P("לפי הטיפוס שהמצביע הוצהר איתו, או לפי האובייקט שהוא באמת מצביע עליו?"),
    P("נבנה טבלה קטנה שעונה על זה בכל שורה, ובסוף נפתור שאלה אמיתית ממבחן.", hold=0.4),
], stage='<div class="kicker">V01 · פונקציות וירטואליות ופולימורפיזם</div><h1>וירטואלית או לא?</h1>'
         '<p>לקבוע בכל קריאה דרך מצביע אם הבחירה לפי הטיפוס המוצהר או לפי האובייקט האמיתי.</p>', layout="title")

idea = Scene("idea", "הרעיון", [
    P("נניח ש<code>Cat</code> יורשת מ<code>Pet</code>, ומצביע מטיפוס <code>Pet*</code> מצביע על אובייקט <code>Cat</code>.",
      say=f"נניח ש{CAT} יורשת מ{PET}, ומצביע מטיפוס {PET} כוכבית מצביע על אובייקט {CAT}.", do=show("i")),
    P("למצביע יש שני טיפוסים: הטיפוס **המוצהר**, <code>Pet*</code>, והטיפוס **האמיתי** של האובייקט, <code>Cat</code>.",
      say=f"למצביע יש שני טיפוסים: הטיפוס המוצהר, {PET} כוכבית, והטיפוס האמיתי של האובייקט, {CAT}.",
      do=show("i-c1")),
    P("הקומפיילר מכיר רק את הטיפוס המוצהר. את האובייקט האמיתי רואים רק בזמן ריצה.", hold=0.3),
    P("אז מי מנצח? שאלה אחת מכריעה: האם הפונקציה מוגדרת <code>virtual</code> במחלקה של המצביע?",
      say="אז מי מנצח? שאלה אחת מכריעה: האם הפונקציה מוגדרת וירטואלית במחלקה של המצביע?", do=show("i-c2")),
    P("אם כן, הבחירה נדחית לזמן ריצה, ורצה הגרסה של האובייקט האמיתי.", do=show("i-c3")),
    P("אם לא, הקומפיילר בוחר מראש לפי הטיפוס המוצהר, ולא משנה על מה המצביע מצביע.", do=show("i-c4")),
    P("וכל זה רק בקריאה דרך מצביע או הפניה. קריאה על אובייקט עצמו תמיד לפי הטיפוס שלו.", do=show("i-c5"), hold=0.4),
], stage=f'<div class="cx-stack">{code_idea}'
         + st.card("i-c1", "ex", "מוצהר: <code>Pet*</code> &nbsp;·&nbsp; אמיתי: <code>Cat</code>") + '</div>',
   panel=st.card("i-c2", "rule", "🔑 האם <code>sound</code> מוגדרת <code>virtual</code> ב-<code>Pet</code>?")
         + st.card("i-c3", "ex", "כן: לפי האובייקט <b>האמיתי</b>, בזמן ריצה")
         + st.card("i-c4", "ex", "לא: לפי הטיפוס <b>המוצהר</b>, בקומפילציה")
         + st.card("i-c5", "trap", "⚠️ על אובייקט עצמו (<code>c.f()</code>) אין מה לבחור: הטיפוס שלו"))

ex1 = Scene("ex1", "טבלת קריאות", [
    P("הנה התכנית. ב<code>Pet</code> יש שתי פונקציות: <code>sound</code> וירטואלית, ו<code>name</code> רגילה.",
      say=f"הנה התכנית. ב{PET} יש שתי פונקציות: {SOUND}, שהיא וירטואלית, ו{NAME}, שהיא רגילה.", do=show("a")),
    P("<code>Cat</code> כותבת גרסה משלה לשתיהן.", say=f"{CAT} כותבת גרסה משלה לשתיהן.", hold=0.2),
    P("ב<code>main</code> יש אובייקט <code>Cat</code> אחד, מצביע <code>Pet*</code> אליו, והפניה <code>Pet&</code> אליו.",
      say=f"בפונקציה הראשית יש אובייקט {CAT} אחד, מצביע מטיפוס {PET} אליו, והפניה מטיפוס {PET} אליו.",
      do=show("tb", "ao")),
    P("<code>p->sound()</code>: מוצהר <code>Pet*</code>, אמיתי <code>Cat</code>, ו-<code>sound</code> וירטואלית.",
      say=f"{L['p']} חץ {SOUND}: המוצהר {PET}, האמיתי {CAT}, ו{SOUND} וירטואלית ב{PET}.",
      do=row("tb", 0) + cells("tb", 0, 1, 2, 3) + show(f"a-hl{L1[0]}")),
    P("לכן מנצח האובייקט האמיתי, ומודפס <code>Meow</code>.", say=f"לכן מנצח האובייקט האמיתי, ומודפס {MEOW}.",
      do=cells("tb", 0, 4) + show(f"a-t{L1[0]}", "ao-o0")),
    P("<code>p->name()</code>: אותו מצביע, אותו אובייקט. אבל <code>name</code> לא וירטואלית.",
      say=f"{L['p']} חץ {NAME}: אותו מצביע, ואותו אובייקט. אבל {NAME} לא וירטואלית.",
      do=row("tb", 1, 0) + cells("tb", 1, 1, 2, 3) + hide(f"a-hl{L1[0]}") + show(f"a-hl{L1[1]}")),
    P("אז הקומפיילר בחר מראש לפי <code>Pet*</code>, ומודפס <code>Pet</code>.",
      say=f"אז הקומפיילר בחר מראש לפי {PET} כוכבית, ומודפס {PET}.",
      do=cells("tb", 1, 4) + show(f"a-t{L1[1]}", "ao-o1"), hold=0.3),
    P("<code>r.sound()</code>: הפניה עובדת בדיוק כמו מצביע. וירטואלית, ולכן שוב <code>Meow</code>.",
      say=f"{L['r']} נקודה {SOUND}: הפניה עובדת בדיוק כמו מצביע. וירטואלית, ולכן שוב {MEOW}.",
      do=row("tb", 2, 1) + cells("tb", 2, 1, 2, 3, 4) + hide(f"a-hl{L1[1]}")
      + show(f"a-hl{L1[2]}", f"a-t{L1[2]}", "ao-o2")),
    P("<code>c.name()</code>: קריאה על האובייקט עצמו. הטיפוס שלו <code>Cat</code>, ומודפס <code>Cat</code>.",
      say=f"{L['c']} נקודה {NAME}: קריאה על האובייקט עצמו. הטיפוס שלו {CAT}, ומודפס {CAT}.",
      do=row("tb", 3, 2) + cells("tb", 3, 1, 2, 3, 4) + hide(f"a-hl{L1[2]}")
      + show(f"a-hl{L1[3]}", f"a-t{L1[3]}", "ao-o3"), hold=0.3),
    P("שימו לב לשתי השורות הראשונות: אותו מצביע ואותו אובייקט, ובכל זאת שתי תשובות שונות.",
      do=hide("tb-r3", f"a-hl{L1[3]}") + show("a1-c")),
    P("מה שקבע הוא רק העמודה האמצעית: האם הפונקציה וירטואלית.", hold=0.4),
], stage=f'<div class="cx-stack">{code1}{out1}</div>',
   panel=f'<div class="cx-stack">{tbl1}</div>'
         + st.card("a1-c", "rule", "🔑 וירטואלית: האמיתי. לא וירטואלית: המוצהר."))

trap = Scene("trap", "מלכודת", [
    P("ועכשיו מלכודת. ל<code>Cat</code> יש פונקציה נוספת, <code>purr</code>, שאין ל<code>Pet</code> בכלל.",
      say=f"ועכשיו מלכודת. ל{CAT} יש פונקציה נוספת, פֶּר, שאין ל{PET} בכלל.", do=show("b")),
    P("<code>c.purr()</code> עובדת: האובייקט הוא <code>Cat</code>, והפונקציה שלו.",
      say=f"{L['c']} נקודה פֶּר עובדת: האובייקט הוא {CAT}, והפונקציה שלו.", do=show(f"b-hl{LT_OK}", f"b-t{LT_OK}")),
    P("אבל <code>p->purr()</code> לא עוברת קומפילציה, למרות ש<code>p</code> מצביע על חתול.",
      say=f"אבל {L['p']} חץ פֶּר לא עוברת קומפילציה, למרות ש{L['p']} מצביע על חתול.",
      do=hide(f"b-hl{LT_OK}") + show(f"b-hl{LT_BAD}", f"b-t{LT_BAD}")),
    P("הסיבה: הקומפיילר מחפש את השם <code>purr</code> במחלקה המוצהרת, <code>Pet</code>, ושם אין כזה שם.",
      say=f"הסיבה: הקומפיילר מחפש את השם פֶּר במחלקה המוצהרת, {PET}, ושם אין כזה שם.", do=show("b1-c")),
    P("גם אם נוסיף <code>virtual</code> ל<code>purr</code> בתוך <code>Cat</code>, זה עדיין לא יעבור.",
      say=f"גם אם נוסיף וירטואלית לפֶּר בתוך {CAT}, זה עדיין לא יעבור.", hold=0.2),
    P("וירטואליות בוחרת בין גרסאות של פונקציה שהמחלקה המוצהרת כבר מכירה. היא לא מוסיפה שמות חדשים.",
      do=show("b2-c"), hold=0.4),
], stage=f'<div class="cx-stack">{code_trap}</div>',
   panel=st.card("b1-c", "trap", "⚠️ שם הפונקציה נבדק בקומפילציה, במחלקה <b>המוצהרת</b>")
         + st.card("b2-c", "rule", "🔑 וירטואלית רק בוחרת גרסה. את השם המחלקה המוצהרת חייבת להכיר."))

exam = Scene("exam", "שאלה ממבחן", [
    P("שאלה ממבחן: מה מדפיסה התכנית?", do=show("e")),
    P("קודם כל בודקים את המחלקה <code>A</code>: האם <code>show</code> וירטואלית? לא. אין בתכנית אף <code>virtual</code>.",
      say=f"קודם כל בודקים את המחלקה {L['a']}: האם {SHOW} וירטואלית? לא. אין בתכנית אף מילה וירטואלית.",
      do=show("e-hl3")),
    P("כלומר בכל הקריאות כאן, הטיפוס המוצהר קובע, והאובייקט האמיתי לא משנה כלום.", do=show("e1-c"), hold=0.3),
    P("ושימו לב לשמות: <code>b</code> הוא אובייקט מטיפוס <code>A</code>, ו<code>d</code> הוא מטיפוס <code>B</code>.",
      say=f"ושימו לב לשמות: {L['b']} הוא אובייקט מטיפוס {L['a']}, ו{L['d']} הוא מטיפוס {L['b']}.",
      do=hide("e-hl3") + show(f"e-hl{E['A b;']}", f"e-hl{E['B d;']}")),
    P("<code>b.show()</code>: קריאה על אובייקט מטיפוס <code>A</code>. מודפס <code>A</code>.",
      say=f"{L['b']} נקודה {SHOW}: קריאה על אובייקט מטיפוס {L['a']}. מודפס {L['a']}.",
      do=hide(f"e-hl{E['A b;']}", f"e-hl{E['B d;']}") + show(f"e-hl{E['b.show();']}", f"e-t{E['b.show();']}")),
    P("<code>ptr->show()</code>: המצביע מוצהר <code>A*</code> ומצביע על <code>d</code>. לא וירטואלית, אז <code>A</code>.",
      say=f"{PTR} חץ {SHOW}: המצביע מוצהר {L['a']} כוכבית, ומצביע על {L['d']}. לא וירטואלית, אז {L['a']}.",
      do=hide(f"e-hl{E['b.show();']}") + show(f"e-hl{EP1}", f"e-t{EP1}")),
    P("<code>d.show()</code>: אובייקט מטיפוס <code>B</code>. מודפס <code>B</code>.",
      say=f"{L['d']} נקודה {SHOW}: אובייקט מטיפוס {L['b']}. מודפס {L['b']}.",
      do=hide(f"e-hl{EP1}") + show(f"e-hl{E['d.show();']}", f"e-t{E['d.show();']}")),
    P("ואחרי <code>ptr = &b</code>, שוב קריאה דרך <code>A*</code>, והפעם גם האובייקט <code>A</code>. מודפס <code>A</code>.",
      say=f"ואחרי ש{PTR} מצביע על {L['b']}, שוב קריאה דרך {L['a']} כוכבית, והפעם גם האובייקט {L['a']}. מודפס {L['a']}.",
      do=hide(f"e-hl{E['d.show();']}") + show(f"e-hl{E['ptr = &b;']}", f"e-hl{EP2}", f"e-t{EP2}")),
    P("הפלט: <code>AABA</code>.", say=f"הפלט: {L['a']}, {L['a']}, {L['b']}, {L['a']}.",
      do=hide(f"e-hl{E['ptr = &b;']}", f"e-hl{EP2}") + show("q-ok-c"), hold=0.3),
    P("המלכודת היא <code>ABBA</code>: מי שעוקב אחרי האובייקט שהמצביע מצביע עליו. זה נכון רק לפונקציה וירטואלית.",
      say=f"המלכודת היא {L['a']}, {L['b']}, {L['b']}, {L['a']}: מי שעוקב אחרי האובייקט שהמצביע מצביע עליו. זה נכון רק לפונקציה וירטואלית.",
      do=show("q-x-a")),
    P("וגם בשתי התשובות האחרות, לפחות קריאה אחת דרך המצביע מדפיסה את הגרסה של הנגזרת.", do=show("q-x-b", "q-x-d"), hold=0.5),
], stage=f'<div class="cx-stack">{code_ex}</div>',
   panel=f'<div class="qstem"><span class="qid">{Q["id"]}</span>מה מדפיסה התכנית הבאה?</div>'
         + st.options("q", OPTS)
         + st.card("e1-c", "rule", "🔑 אין <code>virtual</code>: הטיפוס המוצהר קובע"))

recap = Scene("recap", "סיכום", [
    P("לסיכום: לכל קריאה דרך מצביע או הפניה יש טיפוס מוצהר וטיפוס אמיתי.", do=show("r-1")),
    P("אם הפונקציה וירטואלית במחלקה המוצהרת, רצה הגרסה של האובייקט האמיתי. אחרת, של הטיפוס המוצהר.",
      do=show("r-2")),
    P("קריאה על אובייקט עצמו תמיד לפי הטיפוס שלו.", do=show("r-3")),
    P("ושם של פונקציה חייב להיות מוכר במחלקה המוצהרת, אחרת זו שגיאת קומפילציה. נתראה ברמה הבאה.",
      do=show("r-4"), hold=0.6),
], stage=f'<div class="cx-stack">{cx.code("r", IDEA, numbers=False, size=44)}</div>',
   panel=st.card("r-1", "rule", "🔑 מוצהר מול אמיתי")
         + st.card("r-2", "rule", "🔑 <code>virtual</code> במחלקה המוצהרת? האמיתי. לא? המוצהר.")
         + st.card("r-3", "ex", "על אובייקט עצמו: הטיפוס שלו")
         + st.card("r-4", "trap", "⚠️ את השם בודקים במחלקה המוצהרת, בקומפילציה"))

VIDEO = Video("V01", "virtual", "וירטואלית או לא?", [title, idea, ex1, trap, exam, recap],
              bank={"24B-B-Q10": "c"})
