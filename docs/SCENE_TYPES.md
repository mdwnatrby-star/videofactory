# Scene types

A story file (`stories/*.json`) has `phrases` (the subtitle lines, in order) and `scenes`.
Each scene starts at the start time of phrase `from` (scene 0 must use `from: 0`) and lasts until the next scene starts.
All three styles implement all seven scene types. Text is Arabic (RTL), but any text works.

| type | purpose | fields |
|---|---|---|
| hook | opening banner | title, ticker[] (strings), date |
| hub | key subject with satellites | title (stamp text, documentary), headline, center, chips[] (up to 3), stamp |
| input | typing / voice query | query, chips[] (2 items struck out) |
| steps | process, last step may be a gate | steps[{label, icon, gate?}] (3 to 5), toggle (infographic) |
| cards | list of items | title, items[{label, icon}] (2 to 4) |
| timeline | dates / progress | labels[{a,b}] (2 to 6), from_val, to_val, badge |
| cta | closing question and follow button | question, button |

Common fields: `chapter` (small label shown in the HUD), `from`.
Icons: passport, id, med, contract, mic, check, shield, doc, lock (add more in `core/common.js`, ICONS, as SVG path data in a 100x100 box).
Story `meta`: title, tag (news style tag), source, source_line (shown on the last scene), ticker (news style).
Story `assets`: `backdrop` (documentary hub image, any 720x1280-ish portrait photo or render), `headline` (optional screenshot shown on the documentary headline card).

Cue timing inside a scene: `sc.cue(f)` returns the time at fraction f (0 to 1) of the scene span. Items reveal at evenly spaced fractions.

Optional story field `phrase_starts` (seconds, one per phrase): overrides the estimated timing. Use when auto detection mis-splits your voice.
