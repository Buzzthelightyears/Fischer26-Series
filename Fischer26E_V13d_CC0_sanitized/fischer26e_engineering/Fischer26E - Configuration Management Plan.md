# Fischer 26E — Configuration management plan (revision 13)

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.

This plan states how the design is identified, how it changes, how its state is recorded and how that record is audited. It
describes mechanisms the package already has and names the ones it does not. Roles are functions; the owner assigns people.

## 1. What is under configuration control

| item | identity | where |
|---|---|---|
| the design (layer 1) | `fischer26e_pd.py`: MTOW, wing, pack, mission; every other module binds to it (`MTOW == pd.MTOW` in each selfcheck) | package root |
| the structure (layer 2) | `fischer26e_sd.py` | package root |
| the analyses (layer 3) | the 33 `fischer26e_*.py` modules; each owns its numbers and imports the rest | package root |
| the generated outputs | 33 chapter pages, 5 generated documents, drawings, wiring, SCAD, ArduPlane parameters and Lua, the ICD | `out/`, `ardupilot/` |
| the claims ledger | `provable_claims.py`: 227 independently recomputed claims, each pinned with `snapshot_of` when it holds a literal | package root |
| the requirements | `requirements_register.py`: every `R-<TAG>-<n>`, issuer, owner, verdict | `out/Fischer26E - Requirements Register.md` |
| the flight configuration | `icd.CONFIG_ITEMS`: ArduPlane version, parameter files, Lua scripts, firmware per LRU | ICD page, QA plan §5 |
| the source pin | `26E-LE-PIN-MANIFEST.sha256`: SHA-256 of every source file in the revision | package root |

An aircraft is identified by its airframe serial and the package revision its build record names. Nothing else identifies it.

## 2. Baselines

A revision is a baseline. It is complete when the five gates pass in order (`build_all.py` → `test_26e.py` →
`provable_claims.py --check` → `audit_crosscheck.py` → `requirements_register.py --check`), the manifest is regenerated,
`Fischer26E - Build State.md` carries the gate record, a handover names what changed and what does not close, and the tree is zipped under
a name never used before, to the owner's naming standard (2026-11-03): `Fischer26E V<revision>` (this revision: `Fischer26E V13d.zip`); every document inside is named `Fischer26E - <Title>` and states the inventor and the rights owner (`owner_line.py`, checked by `TestOwnership`). Revisions 4 to 13 exist; each handover is in the tree.

The aircraft baseline (65.08 kg, 4.70 m², 12S20P, 1.595 h) has been frozen since revision 7; revisions 8 to 13 changed policy,
software, measurement and documents without moving a layer-1 number. A revision that moves a layer-1 number is a re-baseline and
is named as such in its handover (the last was `briefs/Fischer26E - Rebaseline 6.md`).

## 3. Change control

1. A change is proposed as a requirement (`R-<TAG>-<n>`) or a finding (an audit `A-n`, a claim that fails), never as an edit.
2. The change is made in the module that owns the number. No other file types the number (LAYER3-SPEC rule 2; enforced by
   `test_no_duplicated_constant_literals` and `test_no_literal_shadows_an_upstream_constant`).
3. Every claim whose `snapshot_of` names the changed symbol is re-pinned or removed; a claim that still verifies against a stale
   snapshot is the failure mode the ledger exists to catch.
4. The five gates run; the revision is not a baseline until they pass.
5. The change is listed in the handover under "Done" and, if it leaves anything open, under "What does not close".

A change to the flight configuration (parameter set, Lua, firmware) additionally re-opens the ATP lines in QA plan §5 and, until
flown, is marked "unflown" in the ICD configuration table (revisions 8 to 13 are).

## 4. Status accounting

| record | holds | revision |
|---|---|---|
| `Fischer26E - Build State.md` | the gate results of every revision | every |
| `Fischer26E - Completion Status.md` | per discipline, what is and is not done, as a percentage with its basis | every |
| `Fischer26E - Changelog Rev 8-13.md`, the handovers | what changed, by file | every |
| `out/build_manifest.json` | SHA-256 and runtime of every module's listing at the last build | every build |
| the build record (QA plan §3) | the as-built state of each article against the package revision | per article |

## 5. Audits

* Functional: the claims ledger (every stated number recomputed independently) and `audit_crosscheck.py` (58 adjudicated
  contradictions re-tested; 3 remain live and are reported as such, not hidden).
* Physical: the ATP (QA plan §4) is the physical configuration audit of each article; none has been performed.
* Determinism: `test_every_module_is_byte_reproducible` proves two runs of each module produce identical listings
  (`PYTHONHASHSEED` pinned).

## 6. Software configuration

ArduPlane is third-party (GPL v3) and is taken at the version in `icd.CONFIG_ITEMS`; its source is not in this tree. The
parameter set and Lua scripts are generated by `fischer26e_ardu.py` and are the owner's. The Jetson navigation software is
specified in `nav` and a reference implementation of its decision logic is in `jetson/` (revision 13); it is not flight software
and is marked so in its header. GCS software is not selected (R-GCS-2).

## 7. What this plan does not provide

No tool enforces the numbering of revisions or the uniqueness of zip names (the owner's rule, applied by hand). No signature or
access control exists on the tree; the SHA-256 manifest detects alteration, it does not prevent it. No separate release
authority exists: the owner is the only approver. These are decisions for the owner, not defects of the package.
