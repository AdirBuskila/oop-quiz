# -*- coding: utf-8 -*-
"""O02 · פונקציה חיצונית ו-friend — video script (build: tools/video/vid.py O02).

Source: courses/operators/C02.js (lesson + goal). Exam anchor: 19A-B-Q22 (when can a binary operator be defined
inside X? when X is the type of the left operand; key c), which no guided quiz uses. Twin check: it is not the text of
any boss item; the boss 18A-B-Q7 (`2 << x`) and its twins 19A-C-Q21 / 18A-C-Q7 are not shown.
Avoided on purpose: the five C02 quiz items (only operator+(int, V) and which expression compiles; Box with a friend
operator*(int, Box) printing 12 24; a free operator== reading a private field; calling a friend as a.operator+;
which operator cannot be free), the C01 quiz programs, and every C07 boss item.
Worked examples use a new class Score: a member operator+(int) (s + 5 compiles, 2 + s does not), a free
operator+(int, const Score&) through the public get() (no friend needed), then the same free function reading the
private field (error) and the friend declaration that fixes it.
Every output and compile verdict below comes from clang++ (w_code, cached in videos/cpp_cache/).
"""
from vid import P, Scene, Video, show, hide, BANK
import stage as st
import w_code as cx
import w_operators as ox
from w_code import LET as L

# ---------------------------------------------------------------- programs (verified)
CLS = """class Score {
    int pts;
public:
    Score(int p) : pts(p) {}
    int get() const { return pts; }
    Score operator+(int k) const { return Score(pts + k); }
};
"""
M1 = """int main() {
    Score s(10);
    Score a = s + 5;
    Score b = 2 + s;
}"""
SRC1 = CLS + M1
assert cx.compiles(CLS + M1.replace("    Score b = 2 + s;\n", ""))           # s + 5: s.operator+(5)
assert not cx.compiles(SRC1)                                                    # 2 + s: no member of int
ERR1 = cx.errors(SRC1)
assert len(ERR1) == 1 and ERR1[0].startswith("15:") and "invalid operands" in ERR1[0]   # PRE is 4 lines: line 11

FREE = "Score operator+(int k, const Score& s) { return Score(k + s.get()); }\n"
M2 = """int main() {
    Score s(10);
    cout << (s + 5).get() << " ";
    cout << (2 + s).get();
}"""
SRC2 = CLS + FREE + M2
OUT2 = cx.run(SRC2).split()
assert OUT2 == ["15", "12"]
# the free function is what 2 + s calls: the explicit call gives the same, and the member is not involved
assert cx.run(SRC2.replace("(2 + s).get()", "operator+(2, s).get()")) == cx.run(SRC2)
assert not cx.compiles(SRC2.replace("(2 + s).get()", "s.operator+(2, s).get()"))

CLS3 = """class Score {
    int pts;
public:
    Score(int p) : pts(p) {}
    int get() const { return pts; }
    friend Score operator+(int k, const Score& s);
};
Score operator+(int k, const Score& s) {
    return Score(k + s.pts);
}
int main() {
    Score s(10);
    cout << (2 + s).get();
}"""
OUT3 = cx.run(CLS3).split()
assert OUT3 == ["12"]
NOFRIEND = CLS3.replace("    friend Score operator+(int k, const Score& s);\n", "")
assert not cx.compiles(NOFRIEND)
assert any("private member" in e for e in cx.errors(NOFRIEND))

# exam 19A-B-Q22: a member operator+ in X takes care of x + 1 and x + x, never of 1 + x
Q = BANK["19A-B-Q22"]
assert Q["correctId"] == "c"
XM = "struct X {\n    int operator+(int k) const { return k; }\n    int operator+(const X& o) const { return 0; }\n};\n"
EXPRS = ["x + 1", "x + x", "1 + x"]
OK = {e: cx.compiles(XM + "int main() {\n    X x;\n    " + e + ";\n}") for e in EXPRS}
assert OK == {"x + 1": True, "x + x": True, "1 + x": False}
# and a free function covers the case the member cannot
assert cx.compiles(XM + "int operator+(int k, const X& x) { return k; }\nint main() {\n    X x;\n    1 + x;\n}")
OPTS = [(o["id"], o["value"].replace("`X`", "<code>X</code>")) for o in Q["options"]]

# ---------------------------------------------------------------- stage pieces
forms = ox.rewrite("f", [("a + b", "a.operator+(b)", "חבר: פרמטר אחד"), ("a + b", "operator+(a, b)", "חיצונית: שניים")],
                   head=("הביטוי", "הקריאה"), size=36)
code1 = cx.code("a", SRC1, tags={6: ("חבר: (int)", "ctor"), 10: ("s.operator+(5) ✓", "ok"),
                                 11: ("ל-int אין operator+ ✗", "bad")}, size=24)
code2 = cx.code("b", SRC2, tags={8: ("חיצונית: (int, Score)", "copy"), 11: ("s.operator+(5)", "ctor"),
                                 12: ("operator+(2, s)", "copy")}, size=21)
out2 = cx.outstrip("bo", OUT2)
code3 = cx.code("c", CLS3, tags={6: ("friend", "ok"), 9: ("s.pts פרטי", "bad")}, size=27)
out3 = cx.outstrip("co", OUT3)
xtab = ox.rewrite("x", [("x + 1", "x.operator+(1)", "✓"), ("x + x", "x.operator+(x)", "✓"),
                        ("1 + x", "1.operator+(x) ?!", "✗")], size=36)

S, K = L["s"], L["k"]
SCORE = "סְקוֹר"


# ---------------------------------------------------------------- scenes
title = Scene("title", "", [
    P("בסרטון הזה נראה שאופרטור לא חייב להיות פונקציה חברה: הוא יכול להיות גם פונקציה חיצונית."),
    P("נבין מתי חייבים פונקציה חיצונית, ומתי היא צריכה הצהרת friend.",
      say="נבין מתי חייבים פונקציה חיצונית, ומתי היא צריכה הצהרת פְרֶנְד."),
    P("ובסוף נפתור שאלה אמיתית ממבחן.", hold=0.4),
], stage='<div class="kicker">O02 · העמסת אופרטורים והמרות</div><h1>פונקציה חיצונית ו-friend</h1>'
         '<p>להחליט מתי אופרטור חייב להיות פונקציה חיצונית, ומתי צריך friend.</p>', layout="title")

idea = Scene("idea", "שתי צורות", [
    P("ברמה הקודמת ראינו אופרטור חבר: הביטוי נקרא על האופרנד השמאלי, ויש לו פרמטר אחד.",
      do=show("f-r0", "f-c0")),
    P("הצורה השנייה היא פונקציה חיצונית, מחוץ למחלקה. אין לה <code>this</code>, ולכן שני האופרנדים הם פרמטרים.",
      say="הצורה השנייה היא פונקציה חיצונית, מחוץ למחלקה. אין לה דִּיס, ולכן שני האופרנדים הם פרמטרים.",
      do=show("f-r1")),
    P("הביטוי נקרא אז <code>operator+(a, b)</code>: השמאלי הוא הפרמטר הראשון, והימני הוא השני.",
      say=f"הביטוי נקרא אז אופרטור פלוס, ובסוגריים {L['a']} ו{L['b']}. השמאלי הוא הפרמטר הראשון, והימני הוא השני.",
      do=show("f-c1"), hold=0.3),
    P("ההבדל החשוב: לפונקציה חיצונית אין דרישה שהאופרנד השמאלי יהיה מהמחלקה.", do=show("i-1")),
    P("אבל היא גם לא רואה את השדות הפרטיים של המחלקה, אלא אם המחלקה מכריזה עליה כ-friend.",
      say="אבל היא גם לא רואה את השדות הפרטיים של המחלקה, אלא אם המחלקה מכריזה עליה כפְרֶנְד.",
      do=show("i-2"), hold=0.4),
], stage=f'<div class="cx-stack">{forms}</div>',
   panel=st.card("i-1", "rule", "🔑 חיצונית: השמאלי יכול להיות כל טיפוס")
         + st.card("i-2", "trap", "⚠️ חיצונית לא רואה שדות פרטיים, בלי <code>friend</code>"))

ex1 = Scene("ex1", "כשהשמאלי אינו מהמחלקה", [
    P("נתחיל מהמחלקה <code>Score</code>, עם שדה פרטי ואופרטור פלוס חבר שמקבל <code>int</code>.",
      say=f"נתחיל מהמחלקה {SCORE}, עם שדה פרטי, ואופרטור פלוס חבר שמקבל אִינְט.", do=show("a", "a-hl6", "a-t6")),
    P("<code>s + 5</code>: השמאלי הוא <code>s</code>, ולכן זו הקריאה <code>s.operator+(5)</code>. היא מתקמפלת.",
      say=f"{S} פלוס חמש: השמאלי הוא {S}, ולכן זו הקריאה {S}, נקודה, אופרטור פלוס של חמש. היא מתקמפלת.",
      do=hide("a-hl6") + show("a-hl10", "a-t10")),
    P("אבל <code>2 + s</code> הוא ביטוי אחר. כאן השמאלי הוא המספר שתיים, מטיפוס <code>int</code>.",
      say=f"אבל שתיים פלוס {S} הוא ביטוי אחר. כאן השמאלי הוא המספר שתיים, מטיפוס אִינְט.",
      do=hide("a-hl10") + show("a-hl11")),
    P("אופרטור חבר היה צריך להיות פונקציה בתוך <code>int</code>, ולטיפוס <code>int</code> אי אפשר להוסיף פונקציות.",
      say="אופרטור חבר היה צריך להיות פונקציה בתוך אִינְט, ולטיפוס אִינְט אי אפשר להוסיף פונקציות."),
    P("והחבר שכתבנו לא עוזר: הוא מטפל רק בסדר ההפוך. לכן זו שגיאת קומפילציה.", do=show("a-t11"), hold=0.3),
    P("פלוס לא הופך את הסדר בעצמו: כל סדר של אופרנדים צריך פונקציה משלו.", do=hide("a-hl11") + show("a1-c"),
      hold=0.4),
], stage=f'<div class="cx-stack">{code1}</div>',
   panel=st.card("a1-c", "trap", "⚠️ <code>s + 5</code> ו-<code>2 + s</code> הם שתי פונקציות שונות"))

ex2 = Scene("ex2", "הפתרון: פונקציה חיצונית", [
    P("הפתרון הוא פונקציה חיצונית, שהפרמטר הראשון שלה הוא <code>int</code> והשני הוא <code>Score</code>.",
      say=f"הפתרון הוא פונקציה חיצונית, שהפרמטר הראשון שלה הוא אִינְט, והשני הוא {SCORE}.",
      do=show("b", "b-hl8", "b-t8")),
    P("הסדר של הפרמטרים הוא הסדר של האופרנדים: קודם המספר, אחר כך האובייקט.", hold=0.2),
    P("שימו לב שהיא משתמשת רק בפונקציה הציבורית <code>get</code>, ולכן היא לא צריכה שום הרשאה מיוחדת.",
      say="שימו לב שהיא משתמשת רק בפונקציה הציבורית גֶט, ולכן היא לא צריכה שום הרשאה מיוחדת.", do=show("b1-c")),
    P("עכשיו <code>s + 5</code> עדיין הולך לאופרטור החבר, ונותן חמש עשרה.",
      say=f"עכשיו {S} פלוס חמש עדיין הולך לאופרטור החבר, ונותן חמש עשרה.",
      do=hide("b-hl8") + show("b-hl11", "b-t11", "bo", "bo-o0")),
    P("ו-<code>2 + s</code> הולך לפונקציה החיצונית, <code>operator+(2, s)</code>, ונותן שתים עשרה.",
      say=f"ושתיים פלוס {S} הולך לפונקציה החיצונית, אופרטור פלוס של שתיים ו{S}, ונותן שתים עשרה.",
      do=hide("b-hl11") + show("b-hl12", "b-t12", "bo-o1")),
    P("כלומר האופרנד השמאלי בוחר את הצורה: מהמחלקה, אפשר חבר. לא מהמחלקה, חייבים חיצונית.",
      do=hide("b-hl12") + show("b2-c"), hold=0.4),
], stage=f'<div class="cx-stack">{code2}{out2}</div>',
   panel=st.card("b1-c", "ex", "משתמשת רק ב-<code>get()</code> הציבורית: אין צורך ב-<code>friend</code>")
         + st.card("b2-c", "rule", "🔑 השמאלי אינו מהמחלקה: חייבים פונקציה חיצונית"))

ex3 = Scene("ex3", "מתי צריך friend", [
    P("ומה אם הפונקציה החיצונית רוצה לקרוא ישירות את השדה הפרטי <code>pts</code>?",
      say="ומה אם הפונקציה החיצונית רוצה לקרוא ישירות את השדה הפרטי, פּוֹינְטְס?", do=show("c", "c-hl9")),
    P("בלי שום הצהרה, זו שגיאת קומפילציה: פונקציה חיצונית רואה רק את מה שציבורי.", do=show("c-t9")),
    P("ההצהרה <code>friend</code> בתוך המחלקה נותנת לפונקציה הזאת גישה לשדות הפרטיים.",
      say="ההצהרה פְרֶנְד בתוך המחלקה נותנת לפונקציה הזאת גישה לשדות הפרטיים.",
      do=hide("c-hl9") + show("c-hl6", "c-t6")),
    P("עם השורה הזאת התכנית מתקמפלת, ומדפיסה שתים עשרה.", do=show("co", "co-o0"), hold=0.3),
    P("אבל friend לא הופך את הפונקציה לחברה. היא נשארת חיצונית, בלי <code>this</code>, ועם שני פרמטרים.",
      say="אבל פְרֶנְד לא הופך את הפונקציה לחברה. היא נשארת חיצונית, בלי דִּיס, ועם שני פרמטרים.",
      do=hide("c-hl6") + show("c1-c")),
    P("אז friend הוא עניין של הרשאה בלבד: צריך אותו רק כשהפונקציה ניגשת לפרטיים.",
      say="אז פְרֶנְד הוא עניין של הרשאה בלבד: צריך אותו רק כשהפונקציה ניגשת לפרטיים.", do=show("c2-c"), hold=0.4),
], stage=f'<div class="cx-stack">{code3}{out3}</div>',
   panel=st.card("c1-c", "trap", "⚠️ <code>friend</code> היא עדיין פונקציה חיצונית: אין <code>this</code>")
         + st.card("c2-c", "rule", "🔑 <code>friend</code> רק כשצריך גישה לשדות פרטיים"))

exam = Scene("exam", "שאלה ממבחן", [
    P("שאלה ממבחן: באילו מקרים אפשר להגדיר אופרטור בינארי בתוך המחלקה <code>X</code>?",
      say="שאלה ממבחן: באילו מקרים אפשר להגדיר אופרטור בינארי בתוך המחלקה אִקְס?"),
    P("בתוך המחלקה, כלומר כפונקציה חברה. נבדוק שלושה ביטויים מול אופרטור פלוס חבר של <code>X</code>.",
      say="בתוך המחלקה, כלומר כפונקציה חברה. נבדוק שלושה ביטויים מול אופרטור פלוס חבר של אִקְס.", do=show("x")),
    P("<code>x + 1</code>: השמאלי מהמחלקה, והימני מספר. זה מתקמפל.",
      say="אִקְס פלוס אחת: השמאלי מהמחלקה, והימני מספר. זה מתקמפל.", do=show("x-r0", "x-c0")),
    P("<code>x + x</code>: שני האופרנדים מהמחלקה. גם זה מתקמפל.",
      say="אִקְס פלוס אִקְס: שני האופרנדים מהמחלקה. גם זה מתקמפל.", do=show("x-r1", "x-c1")),
    P("<code>1 + x</code>: השמאלי הוא מספר, ואין על מה לקרוא לפונקציה חברה. זה לא מתקמפל.",
      say="אחת פלוס אִקְס: השמאלי הוא מספר, ואין על מה לקרוא לפונקציה חברה. זה לא מתקמפל.",
      do=show("x-r2", "x-c2"), hold=0.3),
    P("אז מה שקובע הוא רק האופרנד השמאלי. התשובה: כאשר <code>X</code> הוא הטיפוס של האופרנד השמאלי.",
      say="אז מה שקובע הוא רק האופרנד השמאלי. התשובה: כאשר אִקְס הוא הטיפוס של האופרנד השמאלי.",
      do=show("q-ok-c", "e1-c")),
    P("המלכודת היא ״השמאלי אבל לא הימני״. ראינו ש-<code>x + x</code> עובד, אז אין דרישה כזאת על הימני.",
      say="המלכודת היא: השמאלי אבל לא הימני. ראינו שאִקְס פלוס אִקְס עובד, אז אין דרישה כזאת על הימני.",
      do=show("q-x-a")),
    P("ושתי התשובות על האופרנד הימני הפוכות: <code>1 + x</code> נכשל, למרות ש-<code>X</code> מימין.",
      say="ושתי התשובות על האופרנד הימני הפוכות: אחת פלוס אִקְס נכשל, למרות שאִקְס מימין.",
      do=show("q-x-b", "q-x-d"), hold=0.5),
], stage=f'<div class="cx-stack">{xtab}'
         + st.card("e1-c", "rule", "🔑 חבר ב-<code>X</code> &larr; השמאלי מטיפוס <code>X</code>") + '</div>',
   panel=f'<div class="qstem"><span class="qid">{Q["id"]}</span>באילו מקרים ניתן להגדיר אופרטור בינארי בתוך '
         f'המחלקה <code>X</code>?</div>' + st.options("q", OPTS))

recap = Scene("recap", "סיכום", [
    P("לסיכום: אופרטור חבר נקרא על האופרנד השמאלי, ולכן השמאלי חייב להיות מהמחלקה.", do=show("r-1", "r-r0")),
    P("כשהשמאלי הוא מספר, זרם או מחלקה אחרת, כותבים פונקציה חיצונית עם שני פרמטרים.", do=show("r-2", "r-c0")),
    P("פונקציה חיצונית רואה רק את הממשק הציבורי. לשדות פרטיים היא צריכה הצהרת friend.",
      say="פונקציה חיצונית רואה רק את הממשק הציבורי. לשדות פרטיים היא צריכה הצהרת פְרֶנְד.", do=show("r-3")),
    P("ו-friend לא הופך אותה לחברה: אין לה <code>this</code>. נתראה ברמה הבאה.",
      say="ופְרֶנְד לא הופך אותה לחברה: אין לה דִּיס. נתראה ברמה הבאה.", do=show("r-4"), hold=0.6),
], stage=f'<div class="cx-stack">{ox.rewrite("r", [("2 + s", "operator+(2, s)", "חיצונית")], size=40)}</div>',
   panel=st.card("r-1", "rule", "🔑 חבר: השמאלי מהמחלקה")
         + st.card("r-2", "rule", "🔑 השמאלי אחר: פונקציה חיצונית, שני פרמטרים")
         + st.card("r-3", "ex", "שדות פרטיים: <code>friend</code>. ממשק ציבורי: לא צריך")
         + st.card("r-4", "trap", "⚠️ <code>friend</code> אינה חברה: אין <code>this</code>"))

VIDEO = Video("O02", "operators", "פונקציה חיצונית ו-friend", [title, idea, ex1, ex2, ex3, exam, recap],
              bank={"19A-B-Q22": "c"})
