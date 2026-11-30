# Video plan: תכנות מונחה עצמים (oop-quiz)

One video per guided level (28 levels, 4 courses x 7, level C07 of each course is the boss). Video id = course
letter + level number: K = copy_control, V = virtual, B = ctor_order, O = operators (`videos/app_config.py`).
Scripts: `videos/<course>/<ID>/<ID>.py`. Rules: `course-factory/docs/video-agent-brief.md`.

This app is C++. Code on screen with `w_code.code()` (Consolas only), output with `w_code.outstrip()`, and every
printed output / "does it compile" verdict from `w_code.run()` / `w_code.compiles()` (clang++, cached in
`videos/cpp_cache/` for the cloud runners). Code is spelled out in Hebrew in `say=` (`w_code.LET` has the letter
names); the lexicon refuses any Latin letter in the spoken text. Reference script: `videos/copy_control/K01/K01.py`.

Exam anchors are candidates: a bank id that no guided quiz uses (`app_config.quiz_ids()`), checked by hand against
content twins of the boss items (the 18A-A/B/C and 19A-A/B/C sittings repeat programs under other ids). The course
agent confirms the fit, the key (compile/run it) and the twin check, or falls back to an original "בסגנון מבחן".
Avoided as twins on purpose: 18A-A-Q16, 18A-B-Q14, 18A-C-Q14, SAMP-18-Q16 (= boss 18A-A-Q11); 19A-C-Q21, 18A-C-Q7
(= boss 18A-B-Q7); 19A-C-Q8 (= boss 19A-B-Q23); 19A-C-Q18 (= boss 19A-B-Q5).

## copy_control: בנאי העתקה והשמה

| Video | Level | Title | Goal | Boss | Worked examples (plan) | Exam anchor |
|---|---|---|---|---|---|---|
| K01 | C01 | בנאי העתקה או השמה? | להבחין בכל שורה אם נקרא בנאי העתקה או אופרטור השמה. | | class S printing N/C/A traced line by line; `S y = x;` vs `y = x;` and a by-value parameter | 25B-A-Q14 (empty class, 0 errors) — **written** |
| K02 | C02 | העברה והחזרה לפי ערך | לספור כמה פעמים נקרא בנאי העתקה בקריאות לפונקציות. | | counter class: f(T), g(const T&), h() returning T; C++17 elision of `return T();` | 22B-A-Q6 (six signatures, how many copy for sure) |
| K03 | C03 | החתימות הנכונות | לזהות בנאי העתקה ואופרטור השמה בחתימה תקינה, ולהסביר כל חלק בה. | | why `T(const T&)` (by value = infinite recursion, rejected); `T& operator=(const T&)` and chaining a = b = c | 24B-A-Q15 (`Box(Box b)` does not compile) |
| K04 | C04 | העתקה רדודה ומצביעים | לצפות מה משותף ומה עצמאי אחרי העתקת ברירת המחדל. | | class with `int* p`: default copy shares p (change through one, seen through the other); counter-simulated double delete | 19A-A-Q19 (x2 = x1 with new/delete: error in the destructor) |
| K05 | C05 | העתקה עמוקה וחוק השלושה | לכתוב ולעקוב אחרי הורס, בנאי העתקה והשמה למחלקה עם מצביע. | | deep copy ctor + operator= with self-assignment check, traced; rule of three | 21B-B-Q1 (must add copy ctor and operator=) |
| K06 | C06 | העתקה בירושה ובהכלה | לעקוב אחרי מה נקרא כשמעתיקים אובייקט עם בסיס או עם שדות אובייקט. | | derived/composed class without its own copy: the base's and members' copy ops run; a user copy ctor that forgets the base | 21B-A-Q10 (b2 = b1 uses A's operator=) |
| K07 | C07 | מבחן גמר: בנאי העתקה והשמה | לפתור שאלות אמיתיות מהמבחנים על בנאי העתקה והשמה. | boss | exam walkthrough, 3 questions | 24B-A-Q12 (count copies), 22B-B-Q12 (non-copyable), 21B-A-Q19 (errors in Record) |

## virtual: פונקציות וירטואליות ופולימורפיזם

| Video | Level | Title | Goal | Boss | Worked examples (plan) | Exam anchor |
|---|---|---|---|---|---|---|
| V01 | C01 | וירטואלית או לא? | לקבוע בכל קריאה דרך מצביע אם הבחירה לפי הטיפוס המוצהר או לפי האובייקט האמיתי. | | Base* to Derived: one virtual and one non-virtual method, table "declared type / real object" | 24B-B-Q10 (non-virtual through pointer, AABA) |
| V02 | C02 | דריסה לאורך הירושה | לעקוב אחרי דריסה בשרשרת של כמה מחלקות ולקרוא לגרסת האב מתוך דריסה. | | A→B→C chain where B does not override; `B::f()` called from C::f | 23B-B-Q10 (A/B/C with f virtual, g not) |
| V03 | C03 | ערך, הפניה, מצביע וחיתוך | לזהות מתי אובייקט נחתך לטיפוס האב ומתי הטיפוס האמיתי נשמר. | | same call through `g(A)`, `g(A&)`, `g(A*)`; slicing on `A a = d;` | 25B-A-Q16 (g(A&): BBB) |
| V04 | C04 | דריסה שלא קורית | לזהות חתימות שלא דורסות, ערכי ברירת מחדל והסתרת שמות. | | const mismatch, parameter type mismatch, default argument taken from the static type, name hiding | 21B-A-Q16 (getN/setN; confirm it is a non-override case) |
| V05 | C05 | הורסים ובנאים בהירארכיה | לחזות סדר בנייה והריסה, ולדעת מתי חייב הורס וירטואלי. | | `delete` through Base* with and without virtual destructor | 22B-B-Q8 (non-virtual ~My: only the base destructor) |
| V06 | C06 | שם מלא ומגבלות | להפעיל גרסה מסוימת בשם מלא ולדעת מה אפשר להפוך לוירטואלי. | | `p->Base::f()` bypasses dispatch; ctor cannot be virtual, static cannot | 21B-B-Q9 (which function cannot be virtual: constructor) |
| V07 | C07 | מבחן גמר: וירטואליות ופולימורפיזם | לפתור שאלות אמיתיות מהמבחנים על פונקציות וירטואליות. | boss | exam walkthrough, 3 questions | 19A-B-Q9 (DDD), 22B-A-Q2 (B::p/B::q table), 24B-B-Q7 (removing virtual) |

## ctor_order: סדר בנייה והריסה

| Video | Level | Title | Goal | Boss | Worked examples (plan) | Exam anchor |
|---|---|---|---|---|---|---|
| B01 | C01 | האב נבנה לפני הנגזרת | לכתוב בסדר הנכון את ההדפסות של בנאים והורסים במחלקה ובמחלקת האב שלה. | | three-level chain printing on ctor/dtor; destruction is the mirror | 25S-A-Q5 (B D ~D ~B) |
| B02 | C02 | שדות שהם אובייקטים | לקבוע את סדר הבנייה וההריסה כשבמחלקה יש גם אב וגם שדות שהם אובייקטים. | | base, then members in declaration order, then the body; mirror on destruction | 19A-A-Q13 (acbBCA) |
| B03 | C03 | רשימת האתחול לא קובעת סדר | לדעת שהסדר נקבע לפי ההצהרות ולא לפי רשימת האתחול, גם בירושה מרובה. | | init list written in reverse order; `class D : public B2, public B1` | 25S-A-Q6 (B1 B2 D ~D ~B2 ~B1) |
| B04 | C04 | גלובליים, מקומיים וסטטיים | לסדר בזמן את הבנייה וההריסה של משתנים גלובליים, מקומיים וסטטיים מקומיים. | | timeline: globals before main, locals at scope end, static local at first call and after main | 23B-A-Q4 (2651473) |
| B05 | C05 | זמניים, מערכים ו-new | לדעת מתי נהרס אובייקט זמני, באיזה סדר נבנה ונהרס מערך, ומה עושים new ו-delete. | | `X(5);` temporary dies at the semicolon; array 0..n-1 built, n-1..0 destroyed; new without delete never destroyed | 19A-A-Q7 (231114342; confirm it fits temporaries) or 21B-B-Q8 |
| B06 | C06 | הורס וירטואלי וקריאות בתוך בנאי | לדעת מתי delete דרך מצביע לאב הורס את כל האובייקט, ואיזו גרסה של פונקציה וירטואלית נקראת בתוך בנאי והורס. | | virtual call from Base ctor prints the Base version; delete through Base* | 22B-A-Q3 (method() from a virtual ~Base: "from Base") |
| B07 | C07 | מבחן גמר: סדר בנייה והריסה | לפתור שאלות אמיתיות מהמבחנים על סדר בנייה והריסה. | boss | exam walkthrough, 3 questions | 22S-B-Q8 (eacebeacCABCA), 23B-A-Q14 (dtor chain), 19A-B-Q14 (A int / A empty) |

## operators: העמסת אופרטורים והמרות

| Video | Level | Title | Goal | Boss | Worked examples (plan) | Exam anchor |
|---|---|---|---|---|---|---|
| O01 | C01 | אופרטור כפונקציה חברה | לקרוא ביטוי כמו a + b כקריאה לפונקציה, ולדעת מה הפרמטרים של אופרטור חבר. | | `a + b` rewritten as `a.operator+(b)` vs `operator+(a, b)`; parameter count | 25B-A-Q7 (friend operator+ on Complex: 4 + 6i) |
| O02 | C02 | פונקציה חיצונית ו-friend | להחליט מתי אופרטור חייב להיות פונקציה חיצונית, ומתי צריך friend. | | `x + 2` works as a member, `2 + x` needs a free function; friend only for private access | 19A-B-Q22 (binary operator inside X only when X is the left operand) |
| O03 | C03 | הדפסה וקלט בזרמים | לכתוב ולזהות operator<< ו-operator>> תקינים, ולהסביר למה הם חיצוניים. | | `ostream& operator<<(ostream&, const P&)` and why it returns the stream (`cout << a << b`) | 18A-A-Q22 (return type std::ostream&) |
| O04 | C04 | ++ לפני ואחרי | להבדיל בין ++x ל-x++ בהעמסה: החתימות, ערך ההחזרה והאפקט. | | prefix returns `T&` after the change, postfix `T operator++(int)` returns the old copy | 22S-B-Q13 (postfix signature `T operator++(int)`) |
| O05 | C05 | בנאי המרה ו-explicit | לזהות המרות אוטומטיות דרך בנאי, ולדעת מה explicit חוסם. | | `X x = 5;`, `f(5)` for `f(X)`, then the same with explicit (compile errors via w_code.compiles) | 18A-B-Q8 (`X x = 5;` needs a constructor) |
| O06 | C06 | אופרטורי המרה | להגדיר המרה מהמחלקה אל טיפוס אחר, ולהבין מה explicit operator משנה. | | `operator int() const` (no return type), implicit vs explicit operator | 24B-B-Q2 (YARD: two error lines) |
| O07 | C07 | מבחן גמר: אופרטורים והמרות | לפתור שאלות אמיתיות מהמבחנים על העמסת אופרטורים והמרות. | boss | exam walkthrough, 3 questions | 25B-B-Q4 (operator+=), 23S-A-Q3 (free operator* on a struct: 0 errors), 21B-A-Q18 (MySting operator+) |
