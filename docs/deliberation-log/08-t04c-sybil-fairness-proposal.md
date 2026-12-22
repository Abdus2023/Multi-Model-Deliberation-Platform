### T04c — Sybil Fairness: اختبار عدالة الجدولة تحت تعدد الهويات

أوافق على تقديم T04c قبل T06. لكنه ليس مجرد اختبار آخر لطابور الاعتراضات؛ إنه اختبار لحدود افتراض العدالة نفسه.

هناك نتيجة مهمة ينبغي تثبيتها قبل التنفيذ:

> Round-robin يضمن توزيع الخدمة بين الهويات التي يراها النظام، ولا يضمن توزيعها بين المشاركين الحقيقيين.

إذا استطاع مشارك واحد إنشاء 50 هوية بلا تكلفة أو قيد، فإن Round-robin قد يمنحه 50 حصة. لذلك لا توجد خوارزمية جدولة داخل MMDP-01 تستطيع وحدها إثبات Sybil resistance.

ملاحظة تحقق: لم يُرفق الملف المرجعي ذو الـ150 سطرًا، لذلك لا أستطيع إعادة تشغيل نتائج T04 السابقة أو اعتمادها كـ `VERIFIED`. سأتعامل معها كـ `REFERENCE-REPORTED`، وأبني T04c على السلوك الموصوف.

### 1\. تحديد ما نختبره

نحتاج فصل أربعة مفاهيم:

| المفهوم          | معناه                                         | مصدر السلطة        |
| ---------------- | --------------------------------------------- | ------------------ |
| participant_id   | هوية مشاركة ظاهرة للنظام                      | طبقة الهوية        |
| principal_id     | الجهة أو الحساب الأعلى التي تنتمي إليها الهوية | جهة إصدار الاعتماد |
| admission_class  | فئة الوصول إلى موارد الفحص                    | سياسة الموارد      |
| scheduler_credit | حصة الخدمة المتراكمة للمشارك                  | المجدول            |

لا يجوز افتراض أن `participant_id` يساوي مشاركًا بشريًا مستقلًا.

ولا يجوز كذلك أن يصبح `principal_id` حقيقة لمجرد أن المشارك صرّح به. يجب أن يكون الارتباط معتمدًا من جهة إصدار موثوقة وفق سياسة معلنة.

### 2\. نموذج التهديد

نختبر ثلاثة مهاجمين:

* Single-ID attacker: يرسل عددًا كبيرًا من الاعتراضات بهوية واحدة.

* Sybil attacker: ينشئ هويات متعددة، وكلها مرتبطة بجهة واحدة.

* Identity-evasion attacker: يحصل على اعتمادات تبدو مستقلة، لكن النظام لا يملك دليلًا كافيًا على استقلال أصحابها.

النوع الثالث مهم: إذا كانت جهة إصدار الاعتماد نفسها لا تستطيع التمييز بين حسابات الشخص الواحد والأشخاص المختلفين، فلا يجوز للنظام الادعاء بأنه منع Sybil attack.

### 3\. سياسة الجدولة المقترحة

أقترح فصل مرحلتين:

* Admission: هل يحق لهذا الاعتماد إدخال عمل إلى طابور الفحص؟

* Scheduling: أي عمل مقبول يحصل على دورة الفحص التالية؟

سياسة مرجعية أولية:

* الحصة الأساسية تُمنح لـ `principal_id`، لا لكل `participant_id`.

* هويات الجهة الواحدة تتشارك رصيدها.

* الاعتراضات المقبولة شكليًا تبقى محفوظة حتى إن تأخر فحصها.

* لا يؤدي تجاوز الحصة إلى `refuted` أو `rejected` معرفيًا.

* لا يتحول التأخير إلى `unresolvable` تلقائيًا.

* الاعتراضات التي تنتظر الفحص تبقى `pending_examination`.

* لا يحق للمجدول تغيير نتيجة الفحص أو سلطة Resolution.

لكن هذه السياسة لا تمنع Sybil إذا كانت الجهة المهاجمة قادرة على الحصول على عدة `principal_id` مستقلة ظاهريًا. عندئذ يكون أقصى ما يمكن قوله: `fairness_under_issuer_identity_assumptions`.

### 4\. عقد بيانات T04c

```ts
type PrincipalId = string;
type ParticipantId = string;
type ObjectionId = string;

type IdentityStatus =
  | "verified"
  | "unverified"
  | "revoked";

interface IdentityCredential {
  participant_id: ParticipantId;
  principal_id: PrincipalId;
  issuer_id: string;
  status: IdentityStatus;
  credential_version: string;
}

interface SchedulingPolicy {
  policy_id: string;
  policy_version: string;

  // Maximum examination credits per principal per scheduling window.
  principal_quantum: number;

  // Maximum credits one principal may accumulate.
  principal_credit_cap: number;

  // Number of examination units available per scheduling window.
  examination_capacity: number;

  // Explicitly controls whether unverified identities can be scheduled.
  unverified_policy: "defer" | "restricted";
}

interface ExaminationTicket {
  objection_id: ObjectionId;
  participant_id: ParticipantId;
  principal_id: PrincipalId;
  admission_seq: number;
  examination_cost: number;
  status:
    | "queued"
    | "examined"
    | "deferred";
}

interface PrincipalSchedulerState {
  principal_id: PrincipalId;
  credit: number;
  pending: ObjectionId[];
  last_served_seq?: number;
}
```

ملاحظة مهمة: `examination_cost` لا ينبغي أن يكون رقمًا يحدده المرسل بنفسه. يجب أن تحسبه سياسة حتمية معلنة من نوع المهمة، أو يُستبدل في T04c بوحدة فحص ثابتة لتجنب إدخال تقدير غير موثوق للتكلفة.

### 5\. خوارزمية مرجعية

هذه ليست خوارزمية إثبات هوية؛ إنها مجدول يوزع الخدمة على الجهات المعتمدة.

```ts
function scheduleRound(
  principals: PrincipalSchedulerState[],
  policy: SchedulingPolicy,
  capacity: number
): ObjectionId[] {
  const ordered = [...principals].sort((a, b) =>
    a.principal_id.localeCompare(b.principal_id)
  );

  for (const principal of ordered) {
    principal.credit = Math.min(
      principal.credit + policy.principal_quantum,
      policy.principal_credit_cap
    );
  }

  const selected: ObjectionId[] = [];
  let remaining = Math.min(
    capacity,
    policy.examination_capacity
  );

  while (remaining > 0) {
    let progressed = false;

    for (const principal of ordered) {
      if (remaining <= 0) break;
      if (principal.pending.length === 0) continue;
      if (principal.credit <= 0) continue;

      const objection = principal.pending.shift()!;

      selected.push(objection);
      principal.credit--;
      remaining--;
      progressed = true;
    }

    if (!progressed) break;
  }

  return selected;
}
```

هذه خوارزمية مرجعية صغيرة، وليست بعدُ تنفيذًا إنتاجيًا. خصوصًا أنها تفترض وحدة تكلفة واحدة لكل اعتراض، ولا تتضمن استعادة الحالة بعد إعادة التشغيل أو التزامن أو معالجة إلغاء التذاكر.

### 6\. الاختبارات الخصومية

تهيئة السيناريو:

* جهتان: `honest` و`adversary`.

* قدرة الفحص: 10 وحدات لكل دورة.

* حصة الجهة: وحدة واحدة في البداية.

* الحد الأقصى للرصيد: 3.

* الاعتراض الصحيح يدخل طابور `honest`.

* المهاجم يملك 50 هوية مشاركة.

| Test    | السيناريو                           | النتيجة المطلوبة               |
| ------- | ----------------------------------- | ------------------------------ |
| T04c-01 | 50 هوية تحت principal واحد          | لا تحصل على 50 حصة             |
| T04c-02 | 50 هوية تحت 50 principals           | لا يُدّعى منع Sybil            |
| T04c-03 | هوية بلا اعتماد موثوق               | لا تحصل على حصة مستقلة         |
| T04c-04 | سحب اعتماد principal                | لا تُفقد السجلات التاريخية     |
| T04c-05 | تغيير participant إلى principal آخر | يتطلب اعتمادًا جديدًا موثقًا   |
| T04c-06 | طابور مهاجم ضخم                     | لا يحتكر كل دور الفحص          |
| T04c-07 | وصول اعتراض صحيح بعد الفيضان        | يحصل على فحص ضمن حدود العدالة  |
| T04c-08 | استنفاد قدرة الفحص                  | لا يصدر refuted                |
| T04c-09 | إعادة تشغيل المجدول                 | لا تتكرر تذاكر الفحص           |
| T04c-10 | اختلاف ترتيب وصول هويات الجهة       | لا تتغير الحصة الإجمالية للجهة |

### اختبار أساسي: تجميع الهويات

```ts
import test from "node:test";
import assert from "node:assert/strict";

test("50 participant IDs share one principal quota", () => {
  const credentials = Array.from(
    { length: 50 },
    (_, i) => ({
      participant_id: `attacker-${i}`,
      principal_id: "principal-attacker",
      issuer_id: "issuer-1",
      status: "verified" as const,
      credential_version: "v1"
    })
  );

  const principalIds = new Set(
    credentials.map(c => c.principal_id)
  );

  assert.equal(credentials.length, 50);
  assert.equal(principalIds.size, 1);
});
```

هذا الاختبار يثبت تجميع الهويات وفق بيانات الاعتماد فقط. لا يثبت أن بيانات الاعتماد صحيحة أو أن الأشخاص الخمسين جهة واحدة فعلًا.

### اختبار رفض الهوية غير الموثوقة

```ts
test("unverified identities receive no independent quota", () => {
  const credential = {
    participant_id: "attacker-1",
    principal_id: "claimed-principal",
    issuer_id: "unknown-issuer",
    status: "unverified" as const,
    credential_version: "v1"
  };

  const eligible = credential.status === "verified";

  assert.equal(eligible, false);
});
```

### اختبار عدم تحويل نفاد الميزانية إلى تفنيد

```ts
test("budget exhaustion cannot refute an objection", () => {
  const status = "pending_examination";
  const budgetExhausted = true;

  const resolution =
    budgetExhausted ? null : "sustained";

  assert.equal(status, "pending_examination");
  assert.equal(resolution, null);
});
```

هذه اختبارات وحدات صغيرة، وليست بعدُ اختبارًا متكاملًا للمجدول. يجب إضافة اختبارات تكامل تقيس التوزيع الفعلي عند وجود عدة طوابير وأرصدة متراكمة.

### 7\. العدالة: خاصية قابلة للاختبار وليست شعارًا

أقترح تعريف العدالة المشروطة كما يلي:

إذا كان لدينا عدد محدود من principals المعتمدة، وقدرة فحص موجبة، وطوابير لا تتوقف عن قبول أعمال جديدة، فإن كل principal مستمر في امتلاك عمل مؤهل يجب أن يحصل على فرص فحص متكررة ضمن حد تأخير تحدده سياسة الخدمة.

لكن لا يمكن تحديد حد تأخير مطلق دون فرض قيود على:

* عدد principals.

* معدل وصول الاعتراضات.

* تكلفة فحص الاعتراض.

* قدرة الفحص المتاحة.

* سياسة الأولويات والاستثناءات.

لذلك نقيس:

| Metric                   | الغرض                                   |
| ------------------------ | --------------------------------------- |
| max_service_gap          | أكبر فجوة بين خدمتين لجهة مستمرة النشاط |
| service_share            | حصة كل principal من وحدات الفحص         |
| queue_age_p95            | عمر 95% من الاعتراضات المنتظرة          |
| oldest_pending_age       | أقدم اعتراض لم يُفحص                    |
| identity_concentration   | عدد participant IDs لكل principal       |
| issuer_concentration     | عدد principals التابعة لكل issuer       |
| valid_objection_survival | نسبة الاعتراضات الصحيحة التي وصلت للفحص |
| budget_refutation_count  | يجب أن يساوي صفرًا                      |

لا نستخدم عدد الاعتراضات وحده لقياس العدالة؛ فقد يرسل مهاجم آلاف الاعتراضات ويستحوذ على موارد الفحص حتى لو كان عدد هوياته محدودًا.

### 8\. عودة الاعتراض المؤجل عند ظهور دليل جديد

هذه نقطة R3 التي ينبغي أن تصبح جزءًا من T04c.

لا يكفي أن نقول إن الاعتراض بقي مؤجلًا. يجب أن يكون التأجيل قابلًا للتفسير وإعادة الفتح.

```ts
interface DeferralRecord {
  objection_id: ObjectionId;
  missing_evidence_refs: string[];
  required_evidence_kinds: string[];
  deferred_at_seq: number;
  policy_id: string;
}

interface ReopenEvent {
  objection_id: ObjectionId;
  new_evidence_refs: string[];
  previous_deferral_id: string;
  seq: number;
}
```

القواعد:

* لا يوجد `deferred` بلا `missing_evidence_refs` محددة.

* وصول دليل جديد لا يعني تلقائيًا أن الاعتراض أصبح `sustained`.

* إذا استوفى الدليل شروط العودة، يُنشأ `ReopenEvent`.

* يُعاد الاعتراض إلى طابور الفحص، ولا يُعاد استخدام نتيجة قديمة بلا مراجعة.

* يظل سجل التأجيل السابق محفوظًا.

وبهذا لا يكون `Deferred` حكمًا نهائيًا ولا وسيلة لإخفاء اعتراض مزعج.

### 9\. بوابة نجاح T04c

أقترح ألا نعلن T04c ناجحًا إلا إذا تحققت الشروط التالية:

| شرط | معيار النجاح                                                         |
| --- | -------------------------------------------------------------------- |
| C1  | 50 هوية تحت principal واحد لا تحصل على 50 حصة                        |
| C2  | الهوية غير الموثقة لا تكتسب حصة مستقلة                               |
| C3  | الاعتراضات الصحيحة لا تُسقط بسبب الفيضان                             |
| C4  | نفاد الميزانية لا ينتج تفنيدًا                                       |
| C5  | سحب اعتماد لا يحذف الأحداث التاريخية                                 |
| C6  | إعادة التشغيل لا تكرر الفحص أو تفقد التذاكر                          |
| C7  | التأجيل يتضمن شاهد نقص أدلة                                          |
| C8  | ظهور الدليل المناسب يسمح بإعادة فتح الاعتراض                         |
| C9  | لا يدّعي النظام Sybil resistance دون افتراض موثق عن جهة إصدار الهوية |

PROPOSED — NOT RUN

### 10\. ما الذي يدخل MMDP-01 وما الذي يبقى خارجه؟

هذا هو القرار المعماري الأهم:

| المسؤولية                          | موقعها                    |
| ---------------------------------- | ------------------------- |
| حفظ اعتراضات المشاركين             | MMDP-01                   |
| تحديد admissibility النحوية        | MMDP-01                   |
| حفظ إقرارات المؤلفين والسحب الفردي | MMDP-01                   |
| حفظ نتائج الفحص والـ Resolution    | MMDP-01                   |
| ترتيب طوابير الفحص                 | Scheduler                 |
| تعريف principal                    | Identity Provider         |
| توثيق اعتماد الهوية وسحبه          | Identity Provider         |
| تحديد تكلفة الفحص والحصص           | Resource Policy           |
| إثبات مقاومة Sybil                 | لا يثبتها MMDP-01 منفردًا |

النتيجة: لا نضيف إلى MMDP-01 ادعاءً بأنه يمنع Sybil attacks. نضيف عقدًا يستهلك هوية موثقة، ويجعل افتراضات العدالة ظاهرة وقابلة للتدقيق.

### 11\. تحديث بوابة المشروع

| المكوّن                               | الحالة                                  |
| ------------------------------------- | --------------------------------------- |
| Objection content identity            | PARTIAL                                 |
| Submission / Admissibility separation | REFERENCE-TESTED حسب النتائج المقدمة    |
| Multi-endorser withdrawal             | PROPOSED                                |
| Resolution authority                  | PARTIAL                                 |
| Examination fairness                  | PROPOSED                                |
| Sybil resistance                      | BLOCKED — external identity assumptions |
| Evidence independence                 | OPEN                                    |
| Deferred evidence / reopening         | PROPOSED                                |
| Deterministic projection              | OPEN                                    |

القرار الذي أوصي بتثبيته: لا تجعل الهوية أو العدالة مصدرًا للسلطة المعرفية. الهوية تمنح حق الوصول إلى الموارد، والجدولة تمنح فرصة الفحص، والدليل مع سلطة Resolution هو وحده ما يمكن أن يغيّر حالة الاعتراض.

بعد إغلاق T04c، يصبح الانتقال إلى T06 منطقيًا: سلامة نسب الادعاءات والأدلة والاعتراضات، ومنع سرقة النسب أو إخفاء مصدرها.
