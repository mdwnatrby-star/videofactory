# Checklist of the owner's asks / قائمة طلبات صاحب المشروع
One file, bilingual. A line is DONE only with proof. `proof` says what was run or looked at. Update this file with every change.

| # | الطلب / Ask | الحالة / State | Proof |
|---|---|---|---|
| 1 | ترتيب ورفع / Tidy and push | DONE (batch 1) | GitHub main 463c951; fresh clone from GitHub: `./setup.sh` SELFCHECK PASS |
| 2 | السلسلة تطابق مخطط الفريق / Chain matches the org chart image | DONE (in batch 2) | `python3 vf.py org next --project P` ends with `MATCH: chain vs org chart image ...`; `tests/test_org_chart.py` |
| 3 | وثيقة الفلسفة / Philosophy doc | DONE (in batch 2) | `docs/PHILOSOPHY.md` (Arabic and English), linked from `README.md` |
| 4 | مولّد أماكن بلا حدود / Place generator, unlimited | DONE (in batch 2) | `modern_stickman/places.py`, 8 presets day and night, params, weather, transitions; `tests/test_places.py`; sample sheet looked at |
| 5 | مولّد شخصيات بلا حدود، بلا موافقة لكل شخصية / Character generator, unlimited, no per-character approval | DONE (in batch 2) | `modern_stickman/stick.py` (`validate_spec`, `seeded`, library); style gate `core/org/style.py`; `tests/test_style.py`; 12-character sheet looked at |
| 6 | ربط النمط بمحرك القصص مع عناوين عربية / Modern Stickman in the story renderer with Arabic captions | DONE (with placeholder voice) | `modern_stickman/story.py` renders a vf-script/1 project at 720x1280 with Arabic karaoke captions. `vf.py produce` runs it for `"style": "modern_stickman"` projects after the lock gate and writes `render/<name>_modern_stickman_qa.json`; the production gate checks QA, length and the style stamp. Proof: original 14-line story, 76.8 s, 720x1280, h264+aac; lock and production gates signed as agent, approval gate left for a human; stills inspected. Limits: placeholder tone only, 2 background rooms, stiff poses |
| 7 | الوكيل الذي يثبّت المستودع يختار الشخصيات والأماكن / Installing agent chooses characters and places | DONE (in batch 2) | `docs/START_HERE.md`, `docs/MODERN_STICKMAN.md`; gate checks style, spec and hash only |
| 8 | مصدر صوت حقيقي / Real voice source | OPEN | only a placeholder tone; real WAVs plug in (`--samir x.wav --lina y.wav`) |
| 9 | دخول GitHub دائم عبر الخزنة / GitHub login in the vault | DONE | the owner saved the login "GitHub login (mdwnatrby-star)" in the vault (listed there, password present). It is used only when a task needs a browser sign-in; no settings are changed |
