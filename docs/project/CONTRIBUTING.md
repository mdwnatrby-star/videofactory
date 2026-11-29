# Contributing checklist

See `AGENTS.md` for the full rules. Short version:

- [ ] I read `docs/ROADMAP.md` and picked something on it (or added my item there)
- [ ] Work is on `main` or a short-lived branch/PR that I will merge promptly and delete
- [ ] `python3 vf.py doctor` passes
- [ ] `python3 -m unittest discover -s tests` passes
- [ ] Touched stories pass `validate` and `lint` (and `visual-audit` for directed stories)
- [ ] Docs and `CHANGELOG.md` updated; `docs/ROADMAP.md` updated if status changed
- [ ] No secrets, no render outputs committed
- [ ] I state honestly what I verified by running, what by looking at frames, and what I did not check
