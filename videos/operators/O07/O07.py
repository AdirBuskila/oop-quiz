# -*- coding: utf-8 -*-
"""O07 · מבחן גמר: אופרטורים והמרות — boss walkthrough (build: tools/video/vid.py O07).

Source: courses/operators/C07.js (the four questions of the lesson). Exam anchors, none of them a quiz or boss item:
  25B-B-Q4   (++a += b++)++ on Number: prints Value: 10 / Value: 4 (key a)
  25B-B-Q15  member binary +, member + int, a global unary + with a static counter: which line prints 1? cout<<+a2 (key b)
  24B-A-Q5   three statements on where conversions A<->B may be defined: one is true (key b)
The plan's candidates 23S-A-Q3 and 21B-A-Q18 were replaced on purpose: 23S-A-Q3 needs `void main` and a struct named
`vector` (ambiguous with std::vector under `using namespace std`, so its key depends on the headers), and 21B-A-Q18's
printed answer `abab` comes from a heap overrun in strcat (undefined behaviour).
Twin check: none of the three repeats the boss items 18A-B-Q7, 19A-B-Q23, 22B-B-Q11, 21S-B-Q16, 21B-A-Q7, 22B-B-Q15
or their twins (19A-C-Q21, 18A-C-Q7, 19A-C-Q8). The two long programs are shown with one-line bodies to fit the
screen; the condensed text is compiled and gives the same output as the bank's text.
Every output and compile verdict below comes from clang++ (w_code, cached in videos/cpp_cache/).
"""
from vid import P, Scene, Video, show, hide, BANK
import re
import stage as st
import w_code as cx
from w_code import LET as L

# ---------------------------------------------------------------- Q1: 25B-B-Q4
Q1 = BANK["25B-B-Q4"]
assert Q1["correctId"] == "a"
EX1_FULL = re.search(r"```cpp\n(.*?)\n```", Q1["question"], re.S).group(1)
EX1 = """class Number {
private:
   int value;
public:
   Number(int v = 0) : value(v) {}
   Number& operator+=(const Number& other) { value += other.value; return *this; }
   Number& operator++() { ++value; return *this; }
   Number operator++(int) { Number temp = *this; value++; return temp; }
   void print() const { cout << "Value: " << value << endl; }
};
int main() {
   Number a(5), b(3);
   (++a += b++)++;
   a.print();
   b.print();
   return 0;
}"""
assert cx.run(EX1_FULL) == cx.run(EX1) == "Value: 10 Value: 4"
assert Q1["options"][0]["value"] == "Value: 10\nValue: 4"
# step by step: after ++a, after b++, after +=, after the outer ++
STEPS = {"++a;": "6 3", "++a; b++;": "6 4", "++a += b++;": "9 4", "(++a += b++)++;": "10 4"}
for stmt, want in STEPS.items():
    s = EX1.replace("(++a += b++)++;", stmt).replace('cout << "Value: " << value << endl;', 'cout << value << " ";')
    assert cx.run(s) == want, (stmt, cx.run(s))
# the outer ++ acts on a itself because += returned a reference; with a by-value += it would hit a copy (9)
BYVAL = EX1.replace("Number& operator+=", "Number operator+=")
assert cx.run(BYVAL) == "Value: 9 Value: 4"
OPTS1 = [(o["id"], o["value"].replace("\n", " / ")) for o in Q1["options"]]

# ---------------------------------------------------------------- Q2: 25B-B-Q15
Q2 = BANK["25B-B-Q15"]
assert Q2["correctId"] == "b"
EX2_FULL = re.search(r"```cpp\n(.*?)\n```", Q2["question"], re.S).group(1)
EX2 = """struct A {
   int value;
   A(int x) : value(x) {}
   int operator+(const A& a) { return -a.value; }
   int operator+(int x) { return 2 * x; }
   friend ostream& operator<< (ostream& os, const A& a);
};
ostream& operator<< (ostream& os, const A& a) { return os << a.value; }
int operator+(const A& a) {
   static int counter = 1;
   return ++counter + a.value;
}
int main()
{
   A a1(4), a2(-1);
   //*********
   return 0;
}"""
LINES2 = {o["id"]: o["value"] for o in Q2["options"][:3]}
assert LINES2 == {"a": "cout<<a2+a1;", "b": "cout<<+a2;", "c": "cout<<a1 + -3;"}
PRINTS = {k: cx.run(EX2.replace("//*********", v)) for k, v in LINES2.items()}
assert PRINTS == {k: cx.run(EX2_FULL.replace("//*********", v)) for k, v in LINES2.items()}
assert PRINTS == {"a": "-4", "b": "1", "c": "-6"}
OPTS2 = [(o["id"], f"<code>{o['value'].replace('<', '&lt;').replace('>', '&gt;')}</code>" if o["id"] in LINES2 else o["value"]) for o in Q2["options"]]

# ---------------------------------------------------------------- Q3: 24B-A-Q5
Q3 = BANK["24B-A-Q5"]
assert Q3["correctId"] == "b" and [o["value"] for o in Q3["options"]][1] == "1"
BOTH = """class B { public: int n = 7; };
class A {
public:
    int n;
    A(const B& b) : n(b.n) {}
    operator B() const { B b; b.n = n; return b; }
};
int main() {
    B b;
    A a = b;
    a.n = 9;
    B c = a;
    cout << a.n << " " << c.n;
}"""
assert cx.run(BOTH) == "9 9"                  # both directions live in A: claim 1 true, claims 2 and 3 false
CLAIMS = [True, False, False]
assert sum(CLAIMS) == 1
SHOW3 = """class A {
public:
    A(const B& b);        // B → A
    operator B() const;   // A → B
};"""
OPTS3 = [(o["id"], o["value"]) for o in Q3["options"]]

# ---------------------------------------------------------------- stage pieces
code1 = cx.code("a", EX1, tags={6: ("מחזיר הפניה", "ok"), 7: ("prefix", "ctor"), 8: ("postfix", "assign")}, size=19)
code2 = cx.code("b", EX2, tags={4: ("a2+a1", "ctor"), 5: ("a1 + -3", "ctor"), 9: ("+a2 (אונרי)", "copy")}, size=22)
code3 = cx.code("c", SHOW3, size=30)
steps = cx.outstrip("s", ["++a → a=6", "b++ → 3, b=4", "a += 3 → a=9", "a++ → a=10"], label="שלבים")


def qstem(q, text):
    return f'<div class="qstem"><span class="qid">{q["id"]}</span>{text}</div>'


B_, A_ = L["b"], L["a"]
PRE, POST = "פְּרִיפִיקְס", "פּוֹסְטְפִיקְס"


# ---------------------------------------------------------------- scenes
title = Scene("title", "", [
    P("זה מבחן הגמר של הקורס על העמסת אופרטורים והמרות."),
    P("נפתור יחד שלוש שאלות אמיתיות ממבחנים, ובכל אחת נשאל את השאלות הנכונות."),
    P("לפני כל שאלה, נסו לפתור לבד.", hold=0.4),
], stage='<div class="kicker">O07 · העמסת אופרטורים והמרות</div><h1>מבחן גמר: אופרטורים והמרות</h1>'
         '<p>לפתור שאלות אמיתיות מהמבחנים על העמסת אופרטורים והמרות.</p>', layout="title")

plan = Scene("plan", "ארבע שאלות", [
    P("כמעט כל שאלה בנושא נפתרת בארבע שאלות.", do=show("p-1")),
    P("מי האופרנד השמאלי? אם הוא מהמחלקה אפשר אופרטור חבר, ואם לא, חייבים פונקציה חיצונית.", do=show("p-2")),
    P("האם הפונקציה צריכה שדות פרטיים? אם כן, היא צריכה friend.",
      say="האם הפונקציה צריכה שדות פרטיים? אם כן, היא צריכה פְרֶנְד.", do=show("p-3")),
    P("prefix או postfix? הראשון מחזיר את האובייקט אחרי השינוי, השני עותק של הישן.",
      say=f"{PRE} או {POST}? הראשון מחזיר את האובייקט אחרי השינוי, השני עותק של הישן.", do=show("p-4")),
    P("ולאיזה כיוון ההמרה? אל המחלקה בבנאי, ומהמחלקה באופרטור המרה.", do=show("p-5"), hold=0.4),
], stage=st.card("p-1", "plain", "<b>ארבע שאלות לכל שאלת מבחן</b>")
         + st.card("p-2", "rule", "1. מי האופרנד השמאלי? מהמחלקה: חבר. אחרת: חיצונית")
         + st.card("p-3", "rule", "2. צריך שדות פרטיים? <code>friend</code>")
         + st.card("p-4", "rule", "3. <code>++x</code> מחזיר את החדש בהפניה, <code>x++</code> עותק של הישן")
         + st.card("p-5", "rule", "4. אל המחלקה: בנאי. החוצה: <code>operator T()</code>"), layout="full")

q1 = Scene("q1", "שאלה 1", [
    P("שאלה ראשונה: מה מדפיסה התכנית? הקוד מוצג כאן בשורות מקוצרות, והוא מתנהג בדיוק כמו המקור.", do=show("a")),
    P("למחלקה <code>Number</code> יש פלוס שווה שמחזיר הפניה, prefix שמחזיר הפניה, ו-postfix שמחזיר עותק.",
      say=f"למחלקה נַאמְבֶּר יש פלוס שווה שמחזיר הפניה, {PRE} שמחזיר הפניה, ו{POST} שמחזיר עותק.",
      do=show("a-hl6", "a-t6", "a-t7", "a-t8")),
    P("כל העניין בשורה אחת: סוגריים, פלוס פלוס <code>a</code>, פלוס שווה <code>b</code> פלוס פלוס, ועוד פלוס פלוס.",
      say=f"כל העניין בשורה אחת: בסוגריים, פלוס פלוס {A_}, פלוס שווה {B_} פלוס פלוס. ואחרי הסוגריים עוד פלוס פלוס.",
      do=hide("a-hl6") + show("a-hl13")),
    P("עצרו ונסו לפתור. ועכשיו נפרק מבפנים החוצה.", hold=0.8),
    P("<code>++a</code>: <code>a</code> עולה לשש, והביטוי הוא <code>a</code> עצמו, בהפניה.",
      say=f"פלוס פלוס {A_}: {A_} עולה לשש, והביטוי הוא {A_} עצמו, בהפניה.", do=show("s", "s-o0")),
    P("<code>b++</code>: הביטוי הוא עותק של הערך הישן, שלוש, ו-<code>b</code> עצמו עולה לארבע.",
      say=f"{B_} פלוס פלוס: הביטוי הוא עותק של הערך הישן, שלוש, ו{B_} עצמו עולה לארבע.", do=show("s-o1")),
    P("עכשיו פלוס שווה: מוסיפים ל-<code>a</code> את העותק, שלוש. <code>a</code> הוא תשע, והביטוי מחזיר את <code>a</code>.",
      say=f"עכשיו פלוס שווה: מוסיפים ל{A_} את העותק, שלוש. {A_} הוא תשע, והביטוי מחזיר את {A_} עצמו.", do=show("s-o2")),
    P("וה-postfix האחרון פועל על מה שפלוס שווה החזיר, כלומר על <code>a</code> עצמו. <code>a</code> הוא עשר.",
      say=f"וה{POST} האחרון פועל על מה שפלוס שווה החזיר, כלומר על {A_} עצמו. {A_} הוא עשר.", do=show("s-o3"), hold=0.3),
    P("ההדפסות: עשר, ואחריו ארבע. זו התשובה.", do=hide("a-hl13") + show("q1-ok-a")),
    P("התשובה עם תשע שוכחת שפלוס שווה מחזיר הפניה. אילו החזיר עותק, ה-postfix האחרון היה מקדם רק את העותק.",
      say=f"התשובה עם תשע שוכחת שפלוס שווה מחזיר הפניה. אילו החזיר עותק, ה{POST} האחרון היה מקדם רק את העותק.",
      do=show("q1-x-b", "q1-x-c")),
    P("והתכנית מתקמפלת: כל אופרטור בשרשרת מוגדר, ופועל על הטיפוס הנכון.", do=show("q1-x-d"), hold=0.5),
], stage=f'<div class="cx-stack">{code1}{steps}</div>',
   panel=qstem(Q1, "מה מדפיסה התכנית?") + st.options("q1", OPTS1))

q2 = Scene("q2", "שאלה 2", [
    P("שאלה שנייה: איזו שורה צריך לשים במקום הכוכביות, כדי שהתכנית תדפיס אחת?", do=show("b")),
    P("במבנה <code>A</code> יש שני אופרטורי פלוס חברים: אחד מקבל <code>A</code>, והשני מקבל <code>int</code>.",
      say="במבנה אֵיי יש שני אופרטורי פלוס חברים: אחד מקבל אֵיי, והשני מקבל אִינְט.", do=show("b-hl4", "b-hl5")),
    P("ומחוץ למבנה יש עוד אופרטור פלוס, עם פרמטר אחד בלבד. לפונקציה חיצונית, פרמטר אחד אומר אופרטור אונרי.",
      do=hide("b-hl4", "b-hl5") + show("b-hl9")),
    P("כלומר פלוס לפני אובייקט, כמו פלוס <code>a2</code>. הוא מקדם מונה סטטי ומוסיף את הערך.",
      say=f"כלומר פלוס לפני אובייקט, כמו פלוס {A_} שתיים. הוא מקדם מונה סטטי, ומוסיף את הערך.", hold=0.6),
    P("<code>a2+a1</code>: השמאלי הוא <code>A</code>, והימני <code>A</code>. האופרטור החבר מחזיר מינוס ארבע.",
      say=f"{A_} שתיים פלוס {A_} אחת: השמאלי הוא אֵיי, והימני אֵיי. האופרטור החבר מחזיר מינוס הערך של {A_} אחת, מינוס ארבע.",
      do=hide("b-hl9") + show("b-hl4", "b-t4", "q2-x-a")),
    P("<code>a1 + -3</code>: הימני הוא <code>int</code>, אז נבחר החבר השני: פעמיים מינוס שלוש, מינוס שש.",
      say=f"{A_} אחת פלוס מינוס שלוש: הימני הוא אִינְט, אז נבחר החבר השני. פעמיים מינוס שלוש, מינוס שש.",
      do=hide("b-hl4") + show("b-hl5", "b-t5", "q2-x-c")),
    P("<code>+a2</code>: אופרנד אחד, ולכן האונרי החיצוני. המונה עולה לשתיים, ועם מינוס אחת יוצא אחת.",
      say=f"פלוס {A_} שתיים: אופרנד אחד, ולכן האונרי החיצוני. המונה עולה לשתיים, ועם מינוס אחת יוצא אחת.",
      do=hide("b-hl5") + show("b-hl9", "b-t9", "q2-ok-b")),
    P("הרצנו את שלוש השורות: מינוס ארבע, אחת, ומינוס שש. התשובה היא פלוס <code>a2</code>.",
      say=f"הרצנו את שלוש השורות: מינוס ארבע, אחת, ומינוס שש. התשובה היא פלוס {A_} שתיים.",
      do=hide("b-hl9") + show("q2-x-d"), hold=0.5),
], stage=f'<div class="cx-stack">{code2}</div>',
   panel=qstem(Q2, "איזו פקודה צריכה להחליף את שורת הכוכביות כדי שהפלט יהיה 1?") + st.options("q2", OPTS2))

q3 = Scene("q3", "שאלה 3", [
    P("שאלה שלישית: שלושה משפטים על המרות בין מחלקה <code>A</code> למחלקה <code>B</code>. כמה מהם נכונים?",
      say="שאלה שלישית: שלושה משפטים על המרות בין מחלקה אֵיי למחלקה בִּי. כמה מהם נכונים?", do=show("t-1", "t-2", "t-3")),
    P("נזכור את הכלל: המרה אל המחלקה היא בנאי, והמרה מהמחלקה היא אופרטור המרה.", hold=0.2),
    P("משפט ראשון: ב-<code>A</code> אפשר גם המרה מ-<code>B</code> אל <code>A</code>, וגם מ-<code>A</code> אל <code>B</code>.",
      say="משפט ראשון: בתוך אֵיי אפשר להגדיר גם המרה מבִּי אל אֵיי, וגם מאֵיי אל בִּי.", do=show("c")),
    P("נכון: בנאי שמקבל <code>B</code> ממיר אל <code>A</code>, ו-<code>operator B</code> ממיר החוצה. שניהם ב-<code>A</code>.",
      say="נכון: בנאי שמקבל בִּי ממיר אל אֵיי, ואופרטור בִּי ממיר החוצה. שניהם בתוך אֵיי.", do=show("t-1ok")),
    P("משפט שני: אם <code>A</code> ממיר אל <code>B</code>, אז ההמרה ההפוכה חייבת להיות ב-<code>B</code>.",
      say="משפט שני: אם אֵיי ממיר אל בִּי, אז ההמרה ההפוכה חייבת להיות בתוך בִּי."),
    P("לא נכון: ראינו עכשיו את שתיהן בתוך <code>A</code>, והקוד הזה מתקמפל ורץ.",
      say="לא נכון: ראינו עכשיו את שתיהן בתוך אֵיי, והקוד הזה מתקמפל ורץ.", do=show("t-2x")),
    P("משפט שלישי: אם <code>A</code> ממיר אל <code>B</code>, אי אפשר להמיר מ-<code>B</code> אל <code>A</code>. גם זה לא נכון.",
      say="משפט שלישי: אם אֵיי ממיר אל בִּי, אי אפשר להגדיר המרה מבִּי אל אֵיי. גם זה לא נכון, מאותה סיבה.",
      do=show("t-3x")),
    P("משפט אחד נכון, ולכן התשובה: אחת.", do=show("q3-ok-b", "q3-x-a", "q3-x-c", "q3-x-d"), hold=0.5),
], stage='<div class="cx-stack">'
         + st.card("t-1", "ex", "1. בתוך <code>A</code>: גם <code>B → A</code> וגם <code>A → B</code>"
                   + '<b id="t-1ok" class="h" style="color:var(--ok)"> ✓</b>')
         + st.card("t-2", "ex", "2. <code>A → B</code> ב-<code>A</code>? אז <code>B → A</code> חייב להיות ב-<code>B</code>"
                   + '<b id="t-2x" class="h" style="color:var(--bad)"> ✗</b>')
         + st.card("t-3", "ex", "3. <code>A → B</code> ב-<code>A</code>? אז אין <code>B → A</code> בכלל"
                   + '<b id="t-3x" class="h" style="color:var(--bad)"> ✗</b>')
         + f'<div id="c" class="h">{code3}</div></div>',
   panel=qstem(Q3, "כמה מהמשפטים על ההמרות בין <code>A</code> ל-<code>B</code> נכונים?") + st.options("q3", OPTS3))

recap = Scene("recap", "סיכום", [
    P("לסיכום הקורס: בכל ביטוי שואלים מי האופרנד השמאלי, וכך יודעים אם האופרטור חבר או חיצוני.", do=show("r-1")),
    P("מספר הפרמטרים מגלה אם האופרטור אונרי או בינארי, ואם זה prefix או postfix.",
      say=f"מספר הפרמטרים מגלה אם האופרטור אונרי או בינארי, ואם זה {PRE} או {POST}.", do=show("r-2")),
    P("מה שמוחזר בהפניה ממשיך לפעול על האובייקט עצמו, ומה שמוחזר לפי ערך הוא עותק.", do=show("r-3")),
    P("והמרות: אל המחלקה בבנאי, החוצה באופרטור המרה, ושתיהן יכולות לשבת באותה מחלקה. בהצלחה במבחן!",
      do=show("r-4"), hold=0.6),
], stage=st.card("r-1", "rule", "🔑 השמאלי מהמחלקה: חבר. אחרת: חיצונית")
         + st.card("r-2", "rule", "🔑 ספרו פרמטרים: אונרי, בינארי, <code>(int)</code> של postfix")
         + st.card("r-3", "rule", "🔑 הפניה: אותו אובייקט. ערך: עותק")
         + st.card("r-4", "rule", "🔑 אל המחלקה: בנאי. החוצה: <code>operator T()</code>"), layout="full")

VIDEO = Video("O07", "operators", "מבחן גמר: אופרטורים והמרות", [title, plan, q1, q2, q3, recap],
              bank={"25B-B-Q4": "a", "25B-B-Q15": "b", "24B-A-Q5": "b"})
