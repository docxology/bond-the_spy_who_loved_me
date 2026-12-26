# Experimental setup {#sec:setup}

The package runs under Python 3.15.2. The manuscript variables
are hydrated by `scripts/z_generate_manuscript_variables.py`, which computes
metrics live from the domain core and resolves every manuscript token in
this tree.

## Canonical scenarios

Every parameter below is a substitution token read back out of
`src/the_spy_who_loved_me/scenario.py`, the module that actually configures
the run — the prose cannot describe a scenario the code did not execute.

* **Detection**: the Neyman-Pearson energy detector is run at a
  false-alarm probability of 0.001 (a fixed seeded waveform).
* **Passive tracking (batch)**: a 600-second scenario at
  a 10-second cadence, yielding 60 bearing
  samples; the target travels at 25 m/s on course
  90° from an initial range of 4000 m;
  the ownship runs a deterministic dogleg (east then north); relative
  bearings are corrupted by 0.5° of seeded noise.
* **Passive tracking (recursive)**: the extended Kalman filter is seeded with
  a coarse initial guess (the batch solution would be an oracle here) and a
  constant-velocity transition; its steady-state error is reported in Section
  @sec:results alongside the batch result.
* **Liparus capture**: a 140 m hold,
  16 m × 14 m mouth, and
  1.5 m required clearance swallowing a
  72 m submarine.
* **Vehicle forensics**: a Lotus-Esprit-grade spec
  (1800 kg dry mass, 2.0 m^3
  displacement) with the critical submersible systems fitted.
* **Passive sonar**: a 160 dB source against a
  70 dB noise floor and 20 dB array
  directivity at 400 Hz; sound speed at 10 °C /
  35 PSU at the surface.
* **Beamforming**: a half-wavelength ULA of 8 elements
  observing a 30° bearing at 20 dB
  element SNR (seeded snapshot), scanned on a 0.5° grid.
  The element SNR is *derived* from the snapshot amplitude and noise standard
  deviation rather than declared separately, so the Cramer-Rao bound in
  Section @sec:results always describes the array that was actually sampled.
  The grid estimate is the canonical (honest) one; the parabolic refinement
  described in Section @sec:results is an opt-in alternative, not the default,
  so the grid-limitation result is reproducible and the two are comparable.
* **Pressure hull**: a 0.8 m radius, 20 mm
  steel (350 MPa yield) cylinder operating at
  40 m depth.

## Mission identity

The mission runs under codename LIPARUS with package version
0.1.0 and a fixed seed. It serves 6
concept modules to the BOND fleet through `bond_api` discovery and the
`GadgetRegistry`.

## Verification

Coverage and lineage are enforced by the package guardrails:
90% line and branch on `src/`, no mock framework, no
leftover template lineage, and a clean `git status` after a path-scoped
commit. The quoted floor is itself read from `[tool.coverage.report]
fail_under` in `pyproject.toml` by
`manuscript_variables.coverage_floor_pct()`, so this sentence cannot claim a
gate stricter than the one that actually runs.
