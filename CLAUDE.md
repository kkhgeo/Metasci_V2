# Metasci_V2 — project instructions

Skills from https://github.com/kkhgeo/METASCI, moved here one at a time after review. Do not copy a
skill over before the author has reviewed it.

- `skills/<pack>/<skill>/` is the only hand-written copy. `codex-skills/` is generated: after any change
  run `node tools/build-agent-skills.mjs` and commit both.
- Moved skills take a `-v2` suffix in the folder name and in the frontmatter `name`, so they can be
  installed beside the METASCI originals.
- A new pack folder must be added to `skills` in `.claude-plugin/plugin.json`.
- Record each change to a skill in its `CHANGELOG.md`, and update the version line in `SKILL.md`.
- Skill instructions are in English. Triggers and user-facing output include Korean.
