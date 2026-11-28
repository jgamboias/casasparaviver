# Casas para viver

## Working rules

- **Do what the user says, do it well, and nothing else.** Reliability over features. Suggestions are welcome as text; never act on them without being told. A question ("how could we…?", "can it be done in…?", "what's the alternative?") gets a written answer, not an implementation. No unrequested builds, installs, publishing or extra files.
- **No recaps.** Don't restate what was done, what was said earlier, or what's pending. Answer only what's new.
- **Do not define next steps unless asked.** The user decides what comes next. Don't add "next step", "sequencing", "order of work", "roadmap" or "then we can…" sections to documents or replies, and don't propose follow-up work on your own.
- **No hosting/deploy** (GitHub Pages or other) until the user says so.
- Raw datasets stay out of git (`/data/`, re-created by `scripts/download_data.sh`); processed data in `site/static/data/` is committed.
- Node: 26 LTS at `~/.local/lib/nodejs/current/bin` (see `.node-version`).
