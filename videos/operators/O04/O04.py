# -*- coding: utf-8 -*-
"""O04 · ++ לפני ואחרי — video script (build: tools/video/vid.py O04).

Source: courses/operators/C04.js (lesson + goal). Exam anchor: 22S-B-Q13 (the best overload of postfix ++ for a class
T: `T operator++(int)`; key b), which no guided quiz uses. Twin check: not the boss 22B-B-Q11 (free ++ forms, 47) nor
21S-B-Q16 (only prefix, count errors); 21S-B-Q9 and 18A-A-Q9 (close to those) are not used.
Avoided on purpose: the five C04 quiz items (C(5) with a = ++c, b = c++; only operator++() and which line fails; the
value of the dummy int; ++(++a) and (a++)++; the free forms adding 10 and 1), and every C07 boss item.
Worked examples use a new struct Clock (hours mod 24): prefix vs postfix at 22 -> 23 -> 0, and a Clock whose copy
constructor prints, to show that only the postfix form copies.
Every output and compile verdict below comes from clang++ (w_code, cached in videos/cpp_cache/).
"""
from vid import P, Scene, Video, show, hide, BANK
import re
import stage as st
import w_code as cx
import w_operators as ox
from w_code import LET as L

# ---------------------------------------------------------------- programs (verified)
CLOCK = """struct Clock {
    int h;
    Clock(int x) : h(x) {}
    Clock& operator++() {
        h = (h + 1) % 24;
        return *this;
    }
    Clock operator++(int) {
        Clock old = *this;
        h = (h + 1) % 24;
        return old;
    }
};
"""
MAIN1 = """int main() {
    Clock c(22);
    Clock p = ++c;
    cout << p.h << " " << c.h << " | ";
    Clock q = c++;
    cout << q.h << " " << c.h;
}"""
SRC1 = CLOCK + MAIN1
OUT1 = cx.run(SRC1).split()
assert OUT1 == ["23", "23", "|", "23", "0"]
# the two expressions are the two calls
assert cx.run(SRC1.replace("++c;", "c.operator++();").replace("c++;", "c.operator++(0);")) == cx.run(SRC1)

COPY = """struct Clock {
    int h;
    Clock(int x) : h(x) {}
    Clock(const Clock& o) : h(o.h) { cout << "copy "; }
    Clock& operator++() { ++h; return *this; }
    Clock operator++(int) { Clock old = *this; ++h; return old; }
};
int main() {
    Clock c(1);
    ++c;
    cout << "| ";
    c++;
}"""
OUT2 = cx.run(COPY).split()
assert OUT2 == ["|", "copy"]

# exam 22S-B-Q13
Q = BANK["22S-B-Q13"]
assert Q["correctId"] == "b"
OPTS = [(o["id"], re.sub(r"`([^`]+)`", r"<code>\1</code>", o["value"])) for o in Q["options"]]
T = "struct T {\n    int n = 0;\n    %s\n};\nint main() {\n    T t;\n    %s;\n}"
B_BODY = "T operator++(int) { T old = *this; ++n; return old; }"
C_BODY = "T& operator++() { ++n; return *this; }"
assert not cx.compiles(T % ("T operator ++;", "t"))                 # no parameter list: not a function at all
assert cx.compiles(T % (B_BODY, "t++"))                             # b: the postfix form
assert cx.compiles(T % (C_BODY, "++t")) and not cx.compiles(T % (C_BODY, "t++"))   # c is the prefix form
D_BODY = "T& operator++(int) { T old = *this; ++n; return old; }"   # d compiles, but returns a dead local
assert cx.compiles(T % (D_BODY, "t++"))

# ---------------------------------------------------------------- stage pieces
sigs = ox.rewrite("i", [("++x", "X& operator++()", "מחזיר את x אחרי השינוי"),
                        ("x++", "X operator++(int)", "מחזיר עותק של הישן")], head=("הביטוי", "החתימה (חבר)"), size=32)
code1 = cx.code("a", SRC1, tags={4: ("prefix", "ctor"), 8: ("postfix", "assign"), 9: ("שומר את הישן", "assign"),
                                 16: ("p = 23", "ctor"), 18: ("q = 23 (הישן)", "assign")}, size=23)
out1 = cx.outstrip("ao", OUT1)
code2 = cx.code("b", COPY, tags={4: ("מדפיס copy", "copy"), 10: ("בלי העתקה", "ok"), 12: ("העתקה", "copy")}, size=25)
out2 = cx.outstrip("bo", OUT2)
code_ex = cx.code("e", "T operator++(int) {\n    T old = *this;\n    // ... מקדמים את *this\n    return old;\n}",
                  tags={1: ("לפי ערך", "ok"), 4: ("old מקומי", "assign")}, size=34)

PRE, POST = "פְּרִיפִיקְס", "פּוֹסְטְפִיקְס"
C = L["c"]


# ---------------------------------------------------------------- scenes
title = Scene("title", "", [
    P("בסרטון הזה נלמד להעמיס את שתי הצורות של פלוס פלוס: לפני המשתנה, ואחריו."),
    P("נראה איך הקומפיילר מבדיל ביניהן, מה כל אחת מחזירה, ולמה."),
    P("ובסוף נפתור שאלה אמיתית ממבחן.", hold=0.4),
], stage='<div class="kicker">O04 · העמסת אופרטורים והמרות</div><h1>++ לפני ואחרי</h1>'
         '<p>להבדיל בין ++x ל-x++ בהעמסה: החתימות, ערך ההחזרה והאפקט.</p>', layout="title")

idea = Scene("idea", "שתי חתימות", [
    P("ל-<code>++</code> יש שתי צורות. <code>++x</code>, לפני המשתנה, נקראת prefix.",
      say=f"לפלוס פלוס יש שתי צורות. פלוס פלוס {L['x']}, לפני המשתנה, נקראת {PRE}.", do=show("i-r0")),
    P("ו-<code>x++</code>, אחרי המשתנה, נקראת postfix.", say=f"ו{L['x']} פלוס פלוס, אחרי המשתנה, נקראת {POST}.",
      do=show("i-r1")),
    P("לשתיהן אופרנד אחד, ולכן כפונקציה חברה לשתיהן אמורים להיות אפס פרמטרים. אז איך מבדילים?", hold=0.2),
    P("הכלל: לצורת ה-postfix מוסיפים פרמטר <code>int</code> מדומה. הוא לא משמש לכלום, רק מבדיל.",
      say=f"הכלל: לצורת ה{POST} מוסיפים פרמטר אִינְט מדומה. הוא לא משמש לכלום, רק מבדיל.",
      do=show("i-c0", "i-c1", "i-1")),
    P("והן גם מחזירות דברים שונים. prefix מחזיר את האובייקט עצמו, אחרי השינוי, בהפניה.",
      say=f"והן גם מחזירות דברים שונים. {PRE} מחזיר את האובייקט עצמו, אחרי השינוי, בהפניה.", do=show("i-2")),
    P("postfix מחזיר עותק של הערך הישן, לפי ערך.", say=f"{POST} מחזיר עותק של הערך הישן, לפי ערך.",
      do=show("i-3"), hold=0.4),
], stage=f'<div class="cx-stack">{sigs}</div>',
   panel=st.card("i-1", "rule", "🔑 <code>(int)</code> מדומה = postfix")
         + st.card("i-2", "ex", "prefix: <code>X&amp;</code>, הערך החדש")
         + st.card("i-3", "ex", "postfix: <code>X</code>, עותק של הישן"))

ex1 = Scene("ex1", "שעון", [
    P("נבנה שעון: <code>h</code> היא השעה, וכל קידום מוסיף שעה, ואחרי עשרים ושלוש חוזרים לאפס.",
      say="נבנה שעון: אֵייץ' היא השעה, וכל קידום מוסיף שעה, ואחרי עשרים ושלוש חוזרים לאפס.", do=show("a")),
    P("ה-prefix מקדם את <code>h</code>, ומחזיר <code>*this</code> בהפניה.",
      say=f"ה{PRE} מקדם את אֵייץ', ומחזיר כוכבית דִּיס, בהפניה.", do=show("a-hl4", "a-t4")),
    P("ה-postfix קודם שומר עותק בשם <code>old</code>, אחר כך מקדם, ומחזיר את העותק.",
      say=f"ה{POST} קודם שומר עותק בשם אוֹלְד, אחר כך מקדם, ומחזיר את העותק.",
      do=hide("a-hl4") + show("a-hl8", "a-t8", "a-hl9", "a-t9")),
    P("עכשיו <code>main</code>. השעון מתחיל בעשרים ושתיים.", say="עכשיו הפונקציה הראשית. השעון מתחיל בעשרים ושתיים.",
      do=hide("a-hl8", "a-hl9") + show("a-hl15", "ao")),
    P("<code>++c</code> מקדם לעשרים ושלוש, ומחזיר את השעון עצמו. לכן גם <code>p</code> מקבל עשרים ושלוש.",
      say=f"פלוס פלוס {C} מקדם לעשרים ושלוש, ומחזיר את השעון עצמו. לכן גם פִּי מקבל עשרים ושלוש.",
      do=hide("a-hl15") + show("a-hl16", "a-t16", "ao-o0", "ao-o1", "ao-o2")),
    P("<code>c++</code> שומר את הערך הישן, עשרים ושלוש, ורק אז מקדם את השעון לאפס.",
      say=f"{C} פלוס פלוס שומר את הערך הישן, עשרים ושלוש, ורק אז מקדם את השעון לאפס.",
      do=hide("a-hl16") + show("a-hl18")),
    P("<code>q</code> מקבל את העותק הישן, עשרים ושלוש, והשעון עצמו כבר באפס.",
      say=f"קְיוּ מקבל את העותק הישן, עשרים ושלוש, והשעון עצמו כבר באפס.",
      do=show("a-t18", "ao-o3", "ao-o4"), hold=0.3),
    P("בשתי הצורות השעון התקדם. ההבדל הוא רק במה שהביטוי מחזיר: החדש, או הישן.",
      do=hide("a-hl18") + show("a1-c"), hold=0.4),
], stage=f'<div class="cx-stack">{code1}</div>',
   panel=f'<div class="cx-stack">{out1}</div>' + st.card("a1-c", "rule", "🔑 שתיהן מקדמות. <code>++c</code> מחזיר את החדש, <code>c++</code> את הישן"))

ex2 = Scene("ex2", "מי מעתיק?", [
    P("ההבדל הזה עולה משהו. נוסיף לשעון בנאי העתקה שמדפיס <code>copy</code>.",
      say="ההבדל הזה עולה משהו. נוסיף לשעון בנאי העתקה שמדפיס קוֹפִּי.", do=show("b", "b-hl4", "b-t4", "bo")),
    P("<code>++c</code> מחזיר הפניה לאובייקט הקיים, ולכן אין שום העתקה.",
      say=f"פלוס פלוס {C} מחזיר הפניה לאובייקט הקיים, ולכן אין שום העתקה.",
      do=hide("b-hl4") + show("b-hl10", "b-t10")),
    P("הקו האנכי מודפס, ועדיין לא הודפסה אף העתקה.", do=hide("b-hl10") + show("bo-o0")),
    P("<code>c++</code> חייב לשמור את הערך הישן, ולכן נבנה עותק: מודפס <code>copy</code>.",
      say=f"{C} פלוס פלוס חייב לשמור את הערך הישן, ולכן נבנה עותק: מודפס קוֹפִּי.",
      do=show("b-hl12", "b-t12", "bo-o1"), hold=0.3),
    P("ואת העותק הזה אי אפשר להחזיר בהפניה: הוא משתנה מקומי, שנעלם כשהפונקציה מסתיימת.",
      do=hide("b-hl12") + show("b1-c")),
    P("לכן postfix מחזיר לפי ערך, ו-prefix, שמחזיר את האובייקט הקיים, יכול להחזיר הפניה.",
      say=f"לכן {POST} מחזיר לפי ערך, ו{PRE}, שמחזיר את האובייקט הקיים, יכול להחזיר הפניה.",
      do=show("b2-c"), hold=0.4),
], stage=f'<div class="cx-stack">{code2}{out2}</div>',
   panel=st.card("b1-c", "trap", "⚠️ הפניה ל-<code>old</code> המקומי = הפניה למשתנה שכבר מת")
         + st.card("b2-c", "rule", "🔑 postfix: לפי ערך. prefix: בהפניה"))

exam = Scene("exam", "שאלה ממבחן", [
    P("שאלה ממבחן: מה ההגדרה המתאימה ביותר להעמסה של postfix פלוס פלוס, במחלקה בשם <code>T</code>?",
      say=f"שאלה ממבחן: מה ההגדרה המתאימה ביותר להעמסה של {POST} פלוס פלוס, במחלקה בשם טִי?"),
    P("שאלה ראשונה: איזה סימן מזהה postfix? הפרמטר <code>int</code> המדומה.",
      say=f"שאלה ראשונה: איזה סימן מזהה {POST}? הפרמטר אִינְט המדומה."),
    P("לכן החתימה בלי פרמטרים היא prefix. זו הצורה של פלוס פלוס לפני המשתנה.",
      say=f"לכן החתימה בלי פרמטרים היא {PRE}. זו הצורה של פלוס פלוס לפני המשתנה.", do=show("q-x-c")),
    P("והשורה בלי סוגריים בכלל אינה פונקציה, ולא מתקמפלת.", do=show("q-x-a"), hold=0.2),
    P("נשארו שתיים עם <code>(int)</code>. מה הן מחזירות? postfix מחזיר את הערך הישן.",
      say=f"נשארו שתיים עם אִינְט בסוגריים. מה הן מחזירות? {POST} מחזיר את הערך הישן.", do=show("e")),
    P("הערך הישן נשמר בעותק מקומי, <code>old</code>, ולכן חייבים להחזיר אותו לפי ערך.",
      say="הערך הישן נשמר בעותק מקומי, אוֹלְד, ולכן חייבים להחזיר אותו לפי ערך.", do=show("e-hl4", "e-t4", "e-t1")),
    P("הגרסה שמחזירה הפניה מתקמפלת, אבל מחזירה הפניה למשתנה שכבר לא קיים. זו המלכודת.",
      do=show("q-x-d", "e1-c")),
    P("התשובה: <code>T operator++(int)</code>, עם החזרה לפי ערך.",
      say="התשובה: טִי, אופרטור פלוס פלוס, עם אִינְט בסוגריים. עם החזרה לפי ערך.",
      do=hide("e-hl4") + show("q-ok-b"), hold=0.5),
], stage=f'<div class="cx-stack">{code_ex}'
         + st.card("e1-c", "trap", "⚠️ <code>T&amp; operator++(int)</code> מתקמפל, אבל מחזיר הפניה ל-<code>old</code> שמת")
         + '</div>',
   panel=f'<div class="qstem"><span class="qid">{Q["id"]}</span>מה ההגדרה המתאימה ביותר להעמסה של '
         f'<code>postfix ++</code> במחלקה <code>T</code>?</div>' + st.options("q", OPTS))

recap = Scene("recap", "סיכום", [
    P("לסיכום: prefix, פלוס פלוס לפני המשתנה, נכתב בלי פרמטר, ומחזיר את האובייקט בהפניה.",
      say=f"לסיכום: {PRE}, פלוס פלוס לפני המשתנה, נכתב בלי פרמטר, ומחזיר את האובייקט בהפניה.",
      do=show("r-1", "r-r0", "r-c0")),
    P("postfix נכתב עם <code>int</code> מדומה, ומחזיר לפי ערך עותק של הערך הישן.",
      say=f"{POST} נכתב עם אִינְט מדומה, ומחזיר לפי ערך עותק של הערך הישן.", do=show("r-2", "r-r1", "r-c1")),
    P("שתיהן משנות את האובייקט. ההבדל הוא בערך שהביטוי מחזיר.", do=show("r-3")),
    P("ו-postfix מעתיק, ולכן כשלא צריך את הערך הישן, prefix זול יותר. נתראה ברמה הבאה.",
      say=f"ו{POST} מעתיק, ולכן כשלא צריך את הערך הישן, {PRE} זול יותר. נתראה ברמה הבאה.", do=show("r-4"), hold=0.6),
], stage=f'<div class="cx-stack">{ox.rewrite("r", [("++x", "X& operator++()"), ("x++", "X operator++(int)")], head=("הביטוי", "החתימה"), size=40)}</div>',
   panel=st.card("r-1", "rule", "🔑 <code>++x</code>: <code>X&amp; operator++()</code>")
         + st.card("r-2", "rule", "🔑 <code>x++</code>: <code>X operator++(int)</code>")
         + st.card("r-3", "ex", "שתיהן מקדמות. החדש מול הישן")
         + st.card("r-4", "trap", "⚠️ postfix מעתיק: הפניה לעותק מקומי אסורה"))

VIDEO = Video("O04", "operators", "++ לפני ואחרי", [title, idea, ex1, ex2, exam, recap], bank={"22S-B-Q13": "b"})
