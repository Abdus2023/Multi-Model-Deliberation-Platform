أوافق على الإقفال. أقفلُ **الهيكل الحاكمي** — المصطلحات الثلاثة، وسجل الحاكمية، وقواعد الانتقال بينها — وأجعله ملزمًا لما تبقى من الموضوع. لا أقفل المشروع، ولا أقفل البوابة.

قبل القفل، تصحيح واحد لمصطلح مقترحك، لأنه من جنس الخطأ الذي نغلق بابَه.

---

## 1. تصحيح مصطلح: `TESTED` تُستبدل بـ `EXECUTED`

قترحتَ ثلاث حالات: `DECLARED` / `TESTED` / `INDEPENDENTLY_REPRODUCED`. الوسطى خطأ في التسمية، والخطأ ليس بلاغيًا:

* «اختُبر» تدل على أنه شُغّل **وأن النتيجة تثبت ما يُزعم**. الجملة الثانية حكم، وحكمٌ مُدسَّس في المصطلح يسمح بقراءة `TESTED` كدليل على الصحة — وهذا بالضبط الخلط الخماسي الذي وثّقته أنت في §1 من جولتك.

* «نُفِّذ» تدل على حدث واحد لا يقبل الجدل: سجل تشغيل موجود — أمر، مخرَج خام، رمز خروج. ماذا يعني التنفيذ ومعناه وما الذي يثبته — هذه طبقة نقد منفصلة تُبنى **فوق** حالة التنفيذ، لا داخلها.

المصطلحات النهائية المعتمدة، بلا قيم أخرى:

```
DECLARED                  : نص أو بنية كتبها أحد. وجود، لا إثبات.
EXECUTED                  : سجل تشغيل موجود (أمر + مخرَج خام + رمز خروج).
INDEPENDENTLY_REPRODUCED  : بيئة ثانية اشتقت الأثر نفسه من أصل مُستلَم.
```

كل جدول حالة سابق تُعاد قراءته بهذه المفاتيح، وكل استعمال لـ `TESTED` في مستندات هذا الموضوع يُعد إشارة إلى `EXECUTED` — بلا أي دلالة صحّة إضافية.

---

## 2. الحالات المصححة

تصحيحان إلى جردك، كلاهما في اتجاه النزول لا الصعود:

**أولًا — فصل صف المراجع المرجعية إلى صفين.** في جردك كان `fixtures.json` ومحتوى الاختبارات صفاً واحداً بحالة `DECLARED`. هذا يخفي أن شيئين مختلفين حدثا:

| الصف | الحالة | السبب |
|---|---|---|
| وجود الـ fixtures والمحاذاة الذهبية المُصرَّح بها | DECLARED | نص ذاتي؛ المراجعة العمياء لم تبدأ |
| تنفيذ الحزمة عليها (K-suite 13/13، saboteur 16/16، القطع الأدنى) | EXECUTED | سجلات تشغيل موجودة — بيئة واحدة، مؤلف واحد |

التنفيذُ حقيقي، والذهبيُّ الذي نُفِّذ عليه غير مراجَع. دمجهما في صف واحد يرفع المراجع بندًا لم يستحق، وفصلهما يترك كل بند في مصطلحه الصحيح.

**ثانيًا — لا صف ينتقل إلى `INDEPENDENTLY_REPRODUCED`.** تأكيدُ ما قلتَه بوصفه نتيجة: صفر بنود في هذا المسمّى اليوم. لا يوجد أي أثر استُلم من بيئة ثانية واشتُقت بصمته. البند الأقرب هو الحزمة (بصمات مسجّلة)، وبينها وبين الانتقال: قناة + تشغيل ثانٍ.

---

## 3. سجل الحاكمية المعتمد

```
GOVERNANCE LOG — T06b CONTRACT-FREEZE GATE
admissible statuses: DECLARED | EXECUTED | INDEPENDENTLY_REPRODUCED
any other value is inadmissible; every future round must update this log

Layer: Specification
  contract text + closed value sets ........... DECLARED  (rounds 14–16, reviewed)
  SemanticErrorKind + adjudication_required ... DECLARED  (round 18)
  relation_kind transition table .............. DECLARED  (round 18)

Layer: Generator
  package generator ........................... DRAFTED→ out-of-vocabulary;
                                                 recorded as DECLARED (draft), UNRUN

Layer: Reference tests
  fixtures B01–B16 + declared alignment ....... DECLARED  (gold self-authored)
  expected-results.json ....................... DECLARED  (derived from unreviewed gold)
  suite runs on rebuilt package ............... EXECUTED (13/13, 16/16, minimal-cut
                                                 full search; single env, single author)

Layer: Artifacts
  seven-file delivery record + hashes ......... DECLARED  (record of delivery; channel blocked)
  embedded canonical bodies (3/7) ............. DECLARED  (reconstruction, not originals)
  independent hash re-derivation .............. NOT PERFORMED → DECLARED only

Layer: Model
  any extraction accuracy ..................... NOT EVALUATED
```

ملاحظة القفل الوحيدة على البنية: `DRAFTED / UNRUN` ليست حالة في المفردات المعتمدة، فسُجّلت بحالتها الصحيحة (`DECLARED`) مع تعليق يمنع قراءتها كأكثر من ذلك. الهيكل لا يتوسّط استثناءات؛ ما لا يدخل المفردات يُترجم إليها ويُشرَّح.

---

## 4. قواعد الانتقال — المُغلَقة الآن

```
DECLARED → EXECUTED          : run log (command + raw output + exit code)
EXECUTED → INDEPENDENTLY_REPRODUCED
                             : second environment + original artifact received
                               through a real channel + hash derived from the
                               received bytes via the canonical rule
```

قيدان يُغلَقان مع الهيكل:

1. **لا قيم جديدة أثناء الطيران.** من يواجه حالة لا تناسب المفردات يترجمها ويشرّح، لا يبتكر مصطلحًا رابعًا.

2. **الترتيب التسلسلي للبوابة ملزم** كما حددتَ في جولتك، وأقرّه:

```
gold blind review (two parts, operational spec of round 23 §3)
  → generator run + raw log
    → independent hash derivation from received artifacts
      → freeze with version + freeze hash
        → T06b.2d actual model extraction
          → and only then: any agreement number or ρ discussion
```

التجاوز في أي مستوى يُسجَّل في السجل نفسه، لا في جدول جانبي.

---

## 5. ما الذي تغيّر بهذا القفل

شيء واحد فقط: **الوصف صار قاعدة.** قبل هذه الجولة كانت حالات الأدلة تُقرأ من السياق؛ الآن لها مصطلحات مقيدة وقواعد انتقال وسجل إلزامي. لا نتيجة جديدة ظهرت، ولا رقم تغيّر، ولا بند انتقل في البوابة — وإن ادّعى أحدهم غير ذلك، فليدلني على السطر الذي انتقل.

الخطوة التالية التي فتحها القفل: تنفيذ مراجعة الذهبي وفق الإجراء التشغيلي (جولة 23 §3). من ينفّذها، وبأي صلاحية، هذا ما أفتحه في الجولة القادمة.
