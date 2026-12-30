# Abstract

The Spy Who Loved Me: LIPARUS — Special-Agent Mission Software is a deterministic special-agent mission model built around
the concepts of *The Spy Who Loved Me* (1977) under mission codename
LIPARUS. It comprises 6 standalone,
infrastructure-free domain modules — passive acoustic detection and
bearing-only tracking, Liparus-class tanker capture, submersible vehicle
conversion forensics, underwater acoustics and the passive sonar equation,
uniform-linear-array beamforming, and pressure-hull collapse/ballast
analysis — exposed to the BOND fleet through a frozen `MissionProvider`
adapter.

Every *measured* quantity in this manuscript is computed live by the domain
core rather than hand-authored, and Section @sec:results marks the one
reported number that is a declared constant instead — the capture timeline.
The passive detector declares the contact at a controlled false-alarm
probability of 0.001 (margin 11.0 dB), and the
two tracking estimators agree on the geometry: batch target-motion analysis
recovers the quarry's position to within 65.4 metres of
truth while the recursive extended Kalman filter settles to a steady-state
position error of 804.5 metres over the same run. The ULA
beamformer resolves the contact to within one 0.5-degree
scan cell of the true bearing (an error of 0.0 degrees)
and, with the opt-in parabolic refinement of the peak, to within
0.112 degrees against a Cramer-Rao floor of
0.23 degrees (Section @sec:results explains why the measured grid
error is grid-limited rather than CRB-limited). The passive sonar equation
yields a detection range of {{ACO_DETECTION_RANGE_M}} metres, and the
Esprit-grade pressure hull survives to a collapse depth of
85 metres (a safety factor of 2.13 at
its operating depth of 40 metres) while requiring
244 L of ballast to reach neutral buoyancy. All simulations
are seeded and fully deterministic, and the test suite holds line and branch
coverage on `src/` at or above 90%.
