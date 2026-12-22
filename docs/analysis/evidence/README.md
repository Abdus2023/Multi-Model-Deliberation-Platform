# Evidence index (`docs/analysis/evidence/`)

This directory holds the raw re-execution logs, extracted sources, and patch derivatives supporting `mmdp-deep-analysis.md` (§10).

| File | Content |
|---|---|
| `block15-py0-source.py` / `block15-py0-run.txt` | block 15's T06b file as extracted; raw re-execution log (RC=0) |
| `block09-py0-source.py` / `block09-py0-run.txt` | block 09's T04 file as extracted; raw failure log (NameError) |
| `block09-py0-patched.py` / `block09-py0-patched-run.txt` | one-line derivative (`valid_oid = v` restored); raw log (4/8 · 5/8 · 8/8) |
| `block07-py0-source.py` / `block07-py0-run.txt` | block 07's Python fragment; raw failure log (fragment, expected) |
| `schema-validation.txt` | metaschema + fastjsonschema + forbidden-field probes, both schemas |

These files are reproductions of the artifacts from branch `arena/9691f0c2` (commit `c79ac72`). They are retained here for provenance and re-execution verification.
