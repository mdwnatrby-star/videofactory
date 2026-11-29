# Philosophy / الفلسفة

![Org chart: the core of this repo](org_chart.jpg)

**كل مشروع في هذا المستودع يتبع هذا المخطط، بهذا الترتيب، والمخرج يوقّع على كل بوابة.**
**Every project in this repo follows this chart, in this order, and the director signs every gate.**

One page in Arabic, one in English. Same meaning. (This is about how the repo works. The video stories are in `stories/philosophy/`.)

---

## العربية

**هذا المستودع مصنع فيديو يعمل بطريقة واحدة: سلسلة عمل كاملة، وكل بوابة فيها يوقّع عليها المخرج.**

1. **ما قبل الإنتاج**: صاحب الفكرة والباحث، ثم كاتب السيناريو، ثم مصمم الشخصيات. ومسؤول الصوت يجهّز الأصوات، ورسام الستوري بورد والمخطط ومدير الإنتاج يجهّزان الخطة.
2. **بوابة القفل**: لا يبدأ الإنتاج قبل أن يوقّع المخرج على كل ما سبق.
3. **الإنتاج**: المحرك والأنيميتر، مدير الكاميرا والحركة، مسؤول الإضاءة، مسؤول الصوت.
4. **بوابة الإنتاج**: يوقّع المخرج بعد التصيير وفحص الجودة.
5. **ما بعد الإنتاج**: المونتير، مسؤول المؤثرات والتلوين، مسؤول الصوت والموسيقى.
6. **بوابة الإجازة**: توقيع إنسان حقيقي فقط. لا يوقّع الوكيل باسم صاحب المشروع.
7. **النشر والتحليل**: الناشر ثم المحلل. وتعود **ورقة الحكم** إلى **الفكرة التالية**، فكل فيديو يغذّي الذي بعده.

المبادئ:
- لا تُتخطى خطوة ولا بوابة. الأمر `python3 vf.py org next --project P` يقول ما الخطوة التالية.
- المستودع مكتوب لوكلاء الذكاء الاصطناعي، وبكلمات بسيطة. أي وكيل يثبّته يختار الشخصيات والأماكن بنفسه داخل النمط المعتمد (Modern Stickman). موافقة صاحب المشروع على النمط تشمل كل شخصية ومكان يُصنع داخله، ولا توقيع على كل واحدة.
- لا خدمات ذكاء اصطناعي خارجية ولا إنفاق. كل شيء يُرسم بالكود.
- الصدق: الفحص الآلي يثبت أن الخطوات تمت بالترتيب، ولا يحكم على الجمال. إنسان ينظر إلى الإطارات. وصوت العلامة المؤقتة ليس كلاماً حقيقياً.

---

## English

**This repo is a video factory that works one way: a full chain of roles, with the director signing every gate.**

1. **Pre-production**: idea owner and researcher, then screenwriter, then character designer. The voice lead prepares voices; the storyboard artist and the planner / production manager prepare the plan.
2. **Lock gate**: production does not start until the director signs all of the above.
3. **Production**: rigger and animator, camera and motion director, lighting lead, sound lead.
4. **Production gate**: the director signs after the render and the quality checks.
5. **Post-production**: editor, effects and colour lead, sound and music lead.
6. **Approval gate**: a real person signs, only. An agent never signs for the owner.
7. **Publish and analysis**: publisher, then analyst. The **verdict paper** returns to the **next idea**, so each video feeds the next.

Principles:
- No step and no gate is skipped. `python3 vf.py org next --project P` names the next step.
- The repo is written for AI agents, in plain words. Any agent that installs it chooses the characters and places itself, inside the approved style (Modern Stickman). The owner's approval of the style covers every character and place made inside it; nothing is signed one by one.
- No external AI services and no spending. Everything is drawn by code.
- Honesty: the automatic checks prove the steps happened, in order. They do not judge beauty. A person looks at the frames. The placeholder voice is a tone, not speech.
