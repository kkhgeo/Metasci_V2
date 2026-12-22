# Provenance

This folder ships with the `meta-writing-v2` skill so the manual travels with the
skills and resolves on any machine.

**Editing source:** `Z:\KKH_Research\META_SCI\claude_writing_manual\` — the build
directory where the corpus work happens (`Writing_Principles_Extraction/by-source/`
→ `bank/` → here). Edit there, then copy the folder over this one.

**Exception:** `00_universal.md` to `06_conclusion.md` have been written by hand in this repository
since 2026-12-22 (meta-writing 1.5.0 and 1.6.0, the predecessor of this skill). Do not overwrite them with the build output. Their
original entries, with quotes and sources, are in `meta-rewriting/references/source-records/`.

Nothing else in the skills reads the `Z:` path. Reach this folder by relative path:

| From | Path |
|---|---|
| `meta-writing-v2/SKILL.md` | `references/claude_writing_manual/` |
| `meta-writing-v2/references/*.md` | `claude_writing_manual/` |

No other skill reads this copy. The METASCI skills `meta-writing-insight` and `meta-writing-korean`
read the files of the old `meta-writing`, so keep that skill installed as long as you use them.

`meta-rewriting` no longer reads this folder — since 2.3.0 (2026-08-18) it
bundles its own subset copy (`meta-rewriting/references/manual/`, files 00–07 +
DECISIONS). When this folder is refreshed from the editing source, re-copy that
subset too (its `_SOURCE.md` records the rule).

Those hold in the repo layout (`skills/metasci_writing/<skill>/`) and in the
installed layout (`~/.claude/skills/<skill>/`) alike.
