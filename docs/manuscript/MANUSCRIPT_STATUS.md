# Manuscript Status — the_spy_who_loved_me (LIPARUS)

Repo type: PROJECT BOND film mission package (`the_spy_who_loved_me` 0.1.0 — a
deterministic mission-software package for *The Spy Who Loved Me* (1977),
mission codename **LIPARUS**; Python).

Manuscript title: *The Spy Who Loved Me: LIPARUS — Special-Agent Mission
Software*.

## Current record

The maintained manuscript source is this directory, `docs/manuscript/`, moved
from the former repository-root `manuscript/` directory on 2026-12-11. At revision
`d6391f49510c5e8e1c74de0b8f0649073ca80e4a` it holds 17 tracked files: the
numbered sections `00_abstract.md` through `99_references.md`, `config.yaml`
(LIPARUS identity and canonical parameters), `references.bib`, `preamble.md`,
`config.yaml.example`, `layer_contract.yaml`, and the render/editing guides
`README.md`, `AGENTS.md`, and `SYNTAX.md`. It is a technical report on the
package's acoustic, tracking, capture, and hull-forensics models and their
measured outputs, not a publication edition.

## Location

`docs/manuscript/` — canonical and maintained. The data-role counterpart is the
generated render tree `output/manuscript/`, which is git-ignored output and
never a source copy; this repository has no `_template_resources/` fixture.

## Evidence boundary

The report is derived from this package's own deterministic computation: every
measured number in the sections is a `{{TOKEN}}` produced by
`src/the_spy_who_loved_me/manuscript_variables.py` from
`docs/manuscript/config.yaml` plus live metrics, and resolved by
`scripts/z_generate_manuscript_variables.py`. No external dataset, survey, or
independent experiment is reported. The evidence for this record is the tracked
`docs/manuscript/` tree and `CITATION.cff` at the revision above; the package's
tests, not this record, are the authority on whether those numbers regenerate.

## Publication boundary

Unpublished and unsubmitted. The citation metadata declares the software
package; the tree carries no DOI, so no DOI fields are present. No target
venue, edition, or archive record is declared for this manuscript. Record the
edition, venue, and source manifest here before adding publication sources.
