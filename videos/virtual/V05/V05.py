# -*- coding: utf-8 -*-
"""V05 · הורסים ובנאים בהירארכיה — video script (build: tools/video/vid.py V05).

Source: courses/virtual/C05.js (lesson + goal). Exam anchor: 22B-B-Q8 (class My with a NON-virtual destructor, a
Derived, `My* obj = new Derived(); delete obj;`; the key is "Hello from ~My()"), which no guided quiz uses. The video
says what the lesson says: by the standard this delete is undefined behaviour; the options have no "undefined", and
what compilers do (and what the exam keys) is that only ~My runs. Not a twin of B06's 22B-A-Q3 (virtual ~Base).
Avoided on purpose: the C05 quiz programs (B/D with virtual ~B; B/D ctor+dtor order; f() from B() and D(); f() from
~D and ~B; the UB question; Shape/Circle), the other virtual-course quizzes and the C07 boss items.
Worked examples use a new three-level chain Device -> Phone -> Smart deleted through a Device*, with and without a
virtual destructor (the second as "what usually happens", marked as undefined behaviour).
Every output below comes from clang++ (w_code.run, cached in videos/cpp_cache/).
"""
from vid import P, Scene, Video, show, hide, BANK
import re
import stage as st
import w_code as cx
from w_code import LET as L


def ln(src, needle):
    hits = [i + 1 for i, s in enumerate(src.split("\n")) if needle in s]
    assert len(hits) == 1, (needle, hits)
    return hits[0]


# ---------------------------------------------------------------- programs (verified)
SRC1 = """struct Device {
    Device()          { cout << "+Dev "; }
    virtual ~Device() { cout << "-Dev "; }
};
struct Phone : Device {
    Phone()  { cout << "+Ph "; }
    ~Phone() { cout << "-Ph "; }
};
struct Smart : Phone {
    Smart()  { cout << "+Sm "; }
    ~Smart() { cout << "-Sm "; }
};
int main() {
    Device* p = new Smart;
    delete p;
}"""
OUT1 = cx.run(SRC1).split()
assert OUT1 == ["+Dev", "+Ph", "+Sm", "-Sm", "-Ph", "-Dev"]
SRC2 = SRC1.replace("    virtual ~Device()", "    ~Device()        ")
OUT2 = cx.run(SRC2).split()
assert OUT2 == ["+Dev", "+Ph", "+Sm", "-Dev"]           # what clang does; by the standard: undefined behaviour
# virtual only in the derived classes does not help a delete through Device*
BAD = SRC2.replace("    ~Phone()", "    virtual ~Phone()")
assert cx.compiles(BAD) and cx._result(BAD)["status"] != "OK"     # still UB: here it even crashes (heap error)
L1 = {k: ln(SRC1, k) for k in ("virtual ~Device()", "Device* p = new Smart;", "delete p;")}
LV2 = ln(SRC2, "~Device()")

# exam 22B-B-Q8
Q = BANK["22B-B-Q8"]
EXQ = re.search(r"```cpp\n(.*?)\n```", Q["question"], re.S).group(1)
EX = """class My {
public:
    ~My() { cout << "Hello from ~My()" << endl; }
};
class Derived : public My {
public:
    ~Derived() { cout << "Hello from ~Derived()" << endl; }
};
int main() {
    My* obj = new Derived();
    delete obj;
    return 0;
}"""
assert cx.run(EXQ) == cx.run(EX) == "Hello from ~My()"
assert Q["correctId"] == "b"
assert cx.run(EX.replace("    ~My()", "    virtual ~My()")) == "Hello from ~Derived() Hello from ~My()"   # option c needs virtual
OPTS = [(o["id"], o["value"].replace("```\n", "").replace("\n```", "").replace("\n", "<br>").replace("`", "")
         .replace("Hello from", "<code>Hello from").replace("()", "()</code>")) for o in Q["options"]]
E = {k: ln(EX, k) for k in ("~My()", "~Derived()", "My* obj", "delete obj;")}

# ---------------------------------------------------------------- stage pieces
code1 = cx.code("a", SRC1, size=25, tags={L1["Device* p = new Smart;"]: ("בנייה", "ctor"), L1["delete p;"]: ("הריסה", "dtor")})
out1 = cx.outstrip("ao", OUT1)
code2 = cx.code("b", SRC2, size=25, tags={LV2: ("בלי virtual", "bad")})
out2 = cx.outstrip("bo", OUT2, label="בדרך כלל")
code_ex = cx.code("e", EX, size=25, tags={E["~My()"]: ("לא וירטואלי", "bad"), E["delete obj;"]: ("רק ההורס של My", "none")})
ORDER = """Device* p = new Smart;   // +Dev +Ph +Sm
delete p;                // -Sm -Ph -Dev"""
code_idea = cx.code("i", ORDER, numbers=False, size=32)

DEV, PH, SM, MY, DER = "דִיוַויס", "פוֹן", "סְמַארְט", "מַיי", "דֶרַייבְד"


def tok(i):
    return show(f"ao-o{i}")


# ---------------------------------------------------------------- scenes
title = Scene("title", "", [
    P("בסרטון הזה נעקוב אחרי בנאים והורסים בשרשרת של ירושה."),
    P("נראה באיזה סדר הם רצים, ולמה מחלקת אב צריכה הורס וירטואלי."),
    P("ובסוף נפתור שאלה אמיתית ממבחן, שבה ההורס לא וירטואלי.", hold=0.4),
], stage='<div class="kicker">V05 · פונקציות וירטואליות ופולימורפיזם</div><h1>הורסים ובנאים בהירארכיה</h1>'
         '<p>לחזות סדר בנייה והריסה, ולדעת מתי חייב הורס וירטואלי.</p>', layout="title")

idea = Scene("idea", "הרעיון", [
    P("אובייקט נגזר נבנה כמו בניין: קודם היסודות של האב, ורק אחר כך הקומות של הנגזרת.", do=show("i", "i-c1")),
    P("ההריסה הפוכה: קודם מפרקים את הקומה העליונה, ובסוף את היסודות.", do=show("i-c2"), hold=0.2),
    P("אבל כשמוחקים דרך מצביע לאב, <code>delete</code> צריך לדעת מה האובייקט האמיתי, כדי להתחיל מההורס הנכון.",
      say="אבל כשמוחקים דרך מצביע לאב, הפקודה דִילִיט צריכה לדעת מה האובייקט האמיתי, כדי להתחיל מההורס הנכון.",
      do=show("i-c3")),
    P("וזו בדיוק השאלה מהרמות הקודמות: בחירה לפי האובייקט האמיתי קורית רק אם ההורס וירטואלי באב.", hold=0.4),
], stage=f'<div class="cx-stack">{code_idea}</div>',
   panel=st.card("i-c1", "ex", "בנייה: מהאב אל הנגזרת")
         + st.card("i-c2", "ex", "הריסה: מהנגזרת אל האב")
         + st.card("i-c3", "rule", "🔑 <code>delete</code> דרך מצביע לאב? צריך הורס <code>virtual</code> באב"))

ex1 = Scene("ex1", "עם הורס וירטואלי", [
    P("שלוש מחלקות בשרשרת: <code>Device</code>, <code>Phone</code>, ו-<code>Smart</code>. כל בנאי מדפיס פלוס, וכל הורס מינוס.",
      say=f"שלוש מחלקות בשרשרת: {DEV}, {PH}, ו{SM}. כל בנאי מדפיס פלוס, וכל הורס מדפיס מינוס.", do=show("a", "ao")),
    P("ושימו לב: ההורס של <code>Device</code> וירטואלי.", say=f"ושימו לב: ההורס של {DEV} וירטואלי.",
      do=show(f"a-hl{L1['virtual ~Device()']}")),
    P("<code>new Smart</code> בונה מלמעלה למטה: <code>Device</code>, אחריו <code>Phone</code>, ובסוף <code>Smart</code>.",
      say=f"ניו {SM} בונה מלמעלה למטה: {DEV}, אחריו {PH}, ובסוף {SM}.",
      do=hide(f"a-hl{L1['virtual ~Device()']}") + show(f"a-hl{L1['Device* p = new Smart;']}", f"a-t{L1['Device* p = new Smart;']}")
      + tok(0) + tok(1) + tok(2)),
    P("כל בנאי מתחיל בבניית האב שלו, ולכן האב תמיד מוכן לפני הנגזרת.", hold=0.2),
    P("<code>delete p</code>: המצביע מוצהר <code>Device*</code>, אבל ההורס וירטואלי, אז מתחילים מהאובייקט האמיתי.",
      say=f"דִילִיט {L['p']}: המצביע מוצהר {DEV} כוכבית, אבל ההורס וירטואלי, אז מתחילים מהאובייקט האמיתי.",
      do=hide(f"a-hl{L1['Device* p = new Smart;']}") + show(f"a-hl{L1['delete p;']}", f"a-t{L1['delete p;']}")),
    P("קודם ההורס של <code>Smart</code>, ואחריו, אוטומטית, ההורסים של <code>Phone</code> ושל <code>Device</code>.",
      say=f"קודם ההורס של {SM}, ואחריו, אוטומטית, ההורסים של {PH} ושל {DEV}.", do=tok(3) + tok(4) + tok(5)),
    P("בדיוק הסדר ההפוך לבנייה. כל חלק של האובייקט נבנה פעם אחת, ונהרס פעם אחת.",
      do=hide(f"a-hl{L1['delete p;']}") + show("a1-c"), hold=0.4),
], stage=f'<div class="cx-stack">{code1}{out1}</div>',
   panel=st.card("a1-c", "rule", "🔑 בנייה מלמעלה למטה, הריסה מלמטה למעלה"))

ex2 = Scene("ex2", "בלי הורס וירטואלי", [
    P("עכשיו נמחק את המילה <code>virtual</code> מההורס של <code>Device</code>. שום דבר אחר לא משתנה.",
      say=f"עכשיו נמחק את המילה וירטואלי מההורס של {DEV}. שום דבר אחר לא משתנה.", do=show("b", f"b-t{LV2}")),
    P("הבנייה זהה, כי בנייה לא עוברת דרך המצביע.", do=show("bo", "bo-o0", "bo-o1", "bo-o2")),
    P("אבל ב-<code>delete p</code> הקומפיילר רואה <code>Device*</code> והורס רגיל, ובוחר מראש את <code>~Device</code>.",
      say=f"אבל בדִילִיט {L['p']}, הקומפיילר רואה מצביע ל{DEV} והורס לא וירטואלי, ובוחר מראש בהורס של {DEV}.",
      do=show("bo-o3")),
    P("ההורסים של <code>Smart</code> ושל <code>Phone</code> לא רצים בכלל. אם הם היו משחררים זיכרון, הוא היה דולף.",
      say=f"ההורסים של {SM} ושל {PH} לא רצים בכלל. אם הם היו משחררים זיכרון, הוא היה דולף.", do=show("b1-c")),
    P("וזה עוד המקרה הטוב. לפי התקן, מחיקה כזאת היא **התנהגות לא מוגדרת**, והשפה לא מבטיחה שום פלט.",
      do=show("b2-c"), hold=0.3),
    P("ואם נוסיף <code>virtual</code> רק להורס של <code>Phone</code>? זה לא יעזור, כי המחיקה נעשית דרך <code>Device*</code>.",
      say=f"ואם נוסיף וירטואלי רק להורס של {PH}? זה לא יעזור, כי המחיקה נעשית דרך מצביע ל{DEV}.", hold=0.2),
    P("לכן הכלל: מחלקה שמיועדת להיות אב, ומוחקים דרכה, מקבלת הורס וירטואלי.", do=show("b3-c"), hold=0.4),
], stage=f'<div class="cx-stack">{code2}{out2}</div>',
   panel=st.card("b1-c", "trap", "⚠️ בפועל בדרך כלל רץ רק <code>~Device</code>")
         + st.card("b2-c", "trap", "⚠️ לפי התקן: התנהגות לא מוגדרת")
         + st.card("b3-c", "rule", "🔑 הורס וירטואלי נכתב באב, במחלקה של המצביע"))

exam = Scene("exam", "שאלה ממבחן", [
    P("שאלה ממבחן: מה מדפיסה התכנית? הקוד כאן מסודר בצפיפות, אבל זהה לקוד שבמבחן.", do=show("e")),
    P("ההורס של <code>My</code> לא וירטואלי, ומוחקים אובייקט <code>Derived</code> דרך <code>My*</code>.",
      say=f"ההורס של {MY} לא וירטואלי, ומוחקים אובייקט {DER} דרך מצביע ל{MY}.",
      do=show(f"e-hl{E['~My()']}", f"e-t{E['~My()']}", f"e-hl{E['delete obj;']}")),
    P("זה בדיוק המקרה שראינו. לפי התקן, זו התנהגות לא מוגדרת, אבל אין תשובה כזאת בין האפשרויות.",
      do=show("e1-c")),
    P("אז שואלים מה קורה בפועל: הקומפיילר בוחר את ההורס לפי הטיפוס המוצהר, ורץ רק <code>~My</code>.",
      say=f"אז שואלים מה קורה בפועל: הקומפיילר בוחר את ההורס לפי הטיפוס המוצהר, ורץ רק ההורס של {MY}.",
      do=show(f"e-t{E['delete obj;']}")),
    P("כך גם בהרצה: מודפסת שורה אחת, מההורס של <code>My</code>.",
      say=f"כך גם בהרצה: מודפסת שורה אחת, מההורס של {MY}.", do=hide(f"e-hl{E['~My()']}", f"e-hl{E['delete obj;']}")
      + show("q-ok-b"), hold=0.3),
    P("שתי השורות, נגזרת ואז אב, היו מודפסות רק אילו ההורס של <code>My</code> היה וירטואלי.",
      say=f"שתי השורות, נגזרת ואז אב, היו מודפסות רק אילו ההורס של {MY} היה וירטואלי.", do=show("q-x-c")),
    P("רק ההורס של הנגזרת לבדו לא קורה אף פעם: גם הורס וירטואלי ממשיך תמיד אל האב.", do=show("q-x-a")),
    P("והתכנית מתקמפלת. הקומפיילר לא חייב אפילו להזהיר על מחיקה כזאת.", do=show("q-x-d"), hold=0.5),
], stage=f'<div class="cx-stack">{code_ex}</div>',
   panel=f'<div class="qstem"><span class="qid">{Q["id"]}</span>מה מדפיסה התכנית הבאה?</div>'
         + st.options("q", OPTS)
         + st.card("e1-c", "trap", "⚠️ לפי התקן: לא מוגדר. בפועל: רק <code>~My</code>"))

recap = Scene("recap", "סיכום", [
    P("לסיכום: בונים מהאב אל הנגזרת, והורסים בסדר ההפוך.", do=show("r-1")),
    P("מחיקה דרך מצביע לאב מגיעה להורס של האובייקט האמיתי רק אם ההורס של האב וירטואלי.", do=show("r-2")),
    P("בלי זה, זו התנהגות לא מוגדרת, ובפועל בדרך כלל רץ רק ההורס של האב.", do=show("r-3")),
    P("ואת המילה וירטואלי כותבים במחלקת האב. נתראה ברמה הבאה.", do=show("r-4"), hold=0.6),
], stage=f'<div class="cx-stack">{cx.code("r", ORDER, numbers=False, size=32)}</div>',
   panel=st.card("r-1", "rule", "🔑 בנייה: אב ← נגזרת. הריסה: נגזרת ← אב.")
         + st.card("r-2", "rule", "🔑 <code>delete</code> דרך אב: הורס <code>virtual</code> באב")
         + st.card("r-3", "trap", "⚠️ בלעדיו: התנהגות לא מוגדרת")
         + st.card("r-4", "ex", "את <code>virtual</code> כותבים באב"))

VIDEO = Video("V05", "virtual", "הורסים ובנאים בהירארכיה", [title, idea, ex1, ex2, exam, recap],
              bank={"22B-B-Q8": "b"})
