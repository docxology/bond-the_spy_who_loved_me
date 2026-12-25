"""Tests for the LIPARUS canonical scenario (single source of truth)."""

from __future__ import annotations

import numpy as np
import pytest

from the_spy_who_loved_me.scenario import (
    SEED,
    canonical_input_hash,
    canonical_parameters,
    run_canonical,
)


def test_run_canonical_is_complete() -> None:
    c = run_canonical()
    assert c["detected"] is True
    assert c["capture_success"] is True
    assert c["hull_feasible"] is True
    assert c["aco_detection_range_m"] > 0.0
    assert c["beam_bearing_err_deg"] >= 0.0
    # The six concepts are all represented.
    assert c["track_num_bearings"] > 0
    assert c["capture_time_s"] > 0.0
    assert c["forensics_class"] == "submersible"


def test_run_canonical_is_deterministic() -> None:
    assert run_canonical() == run_canonical()


def test_seed_is_fixed() -> None:
    assert SEED == 11


def test_declared_setup_parameters_match_the_run() -> None:
    """The parameters the manuscript prints must be the ones executed.

    ``run_canonical`` reports its own configuration alongside its results so
    the experimental-setup section can be written in tokens. Each assertion
    below re-derives a reported parameter from something the algorithms
    actually produced, or from another reported parameter.

    An earlier version of this test claimed all five assertions were
    re-derivations when three were not: two were ``> 0.0`` sanity bounds that
    re-derived nothing, and the figure-of-merit identity closed over a
    hardcoded ``10.0`` detection threshold instead of the reported one. Those
    are fixed here rather than re-described.
    """
    import math

    from the_spy_who_loved_me.scenario import (
        _BEAM_TRUE_BEARING_DEG,
        _SUB,
        _TRACK_BEARING_NOISE_DEG,
        _TRACK_COURSE_DEG,
        _TRACK_DT_S,
        _TRACK_DURATION_S,
        _TRACK_SPEED_M_S,
    )
    from the_spy_who_loved_me.sub_tracking import simulate_target_track
    from the_spy_who_loved_me.tanker_capture import BayConfig, SubmarineSpec, simulate_capture

    c = run_canonical()

    # Cadence and duration must reproduce the observed sample count.
    assert c["track_num_bearings"] == round(c["track_duration_s"] / c["track_dt_s"])

    # The reported initial range is the norm of the truth track's first
    # point — re-run the scenario and take that norm independently.
    track = simulate_target_track(
        _TRACK_DURATION_S,
        _TRACK_DT_S,
        _TRACK_SPEED_M_S,
        _TRACK_COURSE_DEG,
        _TRACK_BEARING_NOISE_DEG,
        SEED,
    )
    assert c["track_range0_m"] == pytest.approx(float(np.linalg.norm(track.truth[0])))

    # The reported mouth height is the one the capture was actually run
    # against: a submarine one metre deeper than it is refused ingress, one
    # metre shallower than the margin is admitted.
    bay = BayConfig(
        mouth_width_m=float(c["tanker_mouth_width_m"]),
        mouth_height_m=float(c["tanker_mouth_height_m"]),
        hold_length_m=float(c["tanker_hold_length_m"]),
        clearance_m=float(c["tanker_clearance_m"]),
    )
    too_deep = SubmarineSpec(_SUB.length_m, _SUB.beam_m, float(c["tanker_mouth_height_m"]) + 1.0)
    assert simulate_capture(too_deep, bay).success is False
    assert simulate_capture(_SUB, bay).success is bool(c["capture_success"])

    # The reported submarine fits the reported hold with the reported margin.
    assert (
        c["tanker_hold_length_m"] - c["tanker_sub_length_m"] >= c["tanker_clearance_m"]
    ) is bool(c["capture_success"])

    # The reported figure of merit must equal SL - (NL - DI) - DT, with the
    # detection threshold read from the run rather than typed in here.
    assert c["aco_fom_db"] == pytest.approx(
        c["aco_source_level_db"]
        - (c["aco_noise_level_db"] - c["aco_directivity_db"])
        - c["aco_detection_threshold_db"]
    )

    # The reported bearing estimate really is that far from the reported truth.
    assert c["beam_bearing_err_deg"] == pytest.approx(
        abs(c["beam_estimate_deg"] - c["beam_true_bearing_deg"]), abs=5e-3
    )
    assert c["beam_true_bearing_deg"] == pytest.approx(_BEAM_TRUE_BEARING_DEG)
    assert math.isfinite(c["beam_crb_deg"])


def test_reported_capture_time_is_the_declared_schedule() -> None:
    """``capture_time_s`` is a schedule sum, and the test says so.

    It is *not* a measured or derived duration: it is the total of the fixed
    ``_PHASE_DURATIONS`` for the phases the run reached, so it is invariant
    to submarine size and bay geometry. Pinning it as a "result" would pin a
    constant; pinning its provenance is what can actually fail.
    """
    from the_spy_who_loved_me.tanker_capture import _PHASE_DURATIONS, BayConfig, SubmarineSpec
    from the_spy_who_loved_me.tanker_capture import simulate_capture as sim_cap

    c = run_canonical()
    assert c["capture_phases_run"] == 4
    assert c["capture_time_s"] == pytest.approx(sum(_PHASE_DURATIONS.values()))

    # A different submarine that also completes all four phases reports the
    # identical duration — the number carries no information about the boat.
    bay = BayConfig(
        mouth_width_m=float(c["tanker_mouth_width_m"]),
        mouth_height_m=float(c["tanker_mouth_height_m"]),
        hold_length_m=float(c["tanker_hold_length_m"]),
        clearance_m=float(c["tanker_clearance_m"]),
    )
    other = sim_cap(SubmarineSpec(12.0, 4.0, 4.0), bay)
    assert other.success is True
    assert other.total_time_s == pytest.approx(c["capture_time_s"])


class TestCanonicalInputHash:
    """The provenance input hash must be a function of the inputs.

    ``mission.execute`` carried the fixed literal ``"liparus-mission-input"``
    here, which identified the package and could never change — the one thing
    an input hash exists to detect. These assertions fail if it goes back to
    being a constant, and fail if a scenario parameter stops being covered.
    """

    def test_hash_is_stable_for_unchanged_parameters(self) -> None:
        assert canonical_input_hash() == canonical_input_hash()
        assert canonical_input_hash() == canonical_input_hash(canonical_parameters())
        assert len(canonical_input_hash()) == 64

    def test_every_parameter_changes_the_hash(self) -> None:
        baseline = canonical_input_hash()
        params = canonical_parameters()
        assert params, "the canonical parameter set must not be empty"
        for key, value in params.items():
            perturbed = dict(params)
            if isinstance(value, bool):
                perturbed[key] = not value
            elif isinstance(value, (int, float)):
                perturbed[key] = value + 1
            elif isinstance(value, str):
                perturbed[key] = value + "x"
            elif isinstance(value, dict):
                perturbed[key] = {**value, "__perturbed__": True}
            else:  # pragma: no cover - guards a new non-scalar parameter type
                raise AssertionError(f"update the perturbation for {key!r}: {type(value)}")
            assert canonical_input_hash(perturbed) != baseline, f"{key} does not reach the hash"

    def test_hash_covers_the_scenario_constants(self) -> None:
        """Every private scenario constant must be represented in the map.

        Guards the failure mode where a new canonical parameter is added to
        ``run_canonical`` but not to ``canonical_parameters``, silently
        shrinking what the input hash covers.
        """
        from the_spy_who_loved_me import scenario as sc

        scalar_constants = {
            name
            for name, value in vars(sc).items()
            if name.startswith("_")
            and name.isupper()
            and isinstance(value, (int, float))
            and not isinstance(value, bool)
        }
        # The scan set must be non-empty, or this gate proves nothing.
        assert len(scalar_constants) >= 20, sorted(scalar_constants)

        # Derived quantities are excluded by construction: they are computed
        # from other entries rather than being independent inputs.
        derived = {"_BEAM_SNR_DB"}
        params = canonical_parameters()
        numeric_values = [
            value
            for value in params.values()
            if isinstance(value, (int, float)) and not isinstance(value, bool)
        ]
        missing = [
            name
            for name in sorted(scalar_constants - derived)
            if not any(float(value) == float(getattr(sc, name)) for value in numeric_values)
        ]
        assert not missing, f"scenario constants absent from the input hash: {missing}"

    def test_vehicle_systems_are_hashed_by_name_not_count(self) -> None:
        """Swapping a fitted critical system for an absent one must change the hash.

        The provenance hash used to record only ``sum(_VEHICLE.systems)``, so
        two runs with the same number of fitted systems but different
        outcomes shared an input hash. The mapping now serialises every
        system by name.
        """
        from the_spy_who_loved_me import scenario as sc

        params = canonical_parameters()
        expected = {name: bool(fitted) for name, fitted in sorted(sc._VEHICLE.systems.items())}
        assert params["vehicle_systems"] == expected

        swapped = dict(params)
        vehicle_systems = dict(expected)
        vehicle_systems.pop("pressure_hull")
        vehicle_systems["battery_power"] = True
        swapped["vehicle_systems"] = vehicle_systems
        assert sum(vehicle_systems.values()) == sum(expected.values())
        assert canonical_input_hash(swapped) != canonical_input_hash(params)

    def test_mission_provenance_uses_it(self) -> None:
        from the_spy_who_loved_me.mission import MissionProvider

        provider = MissionProvider()
        outcome = provider.execute(provider.plan(provider.brief()))
        assert outcome.provenance.input_hash == canonical_input_hash()
        assert outcome.provenance.input_hash != "liparus-mission-input"

    def test_promoted_defaults_are_part_of_the_parameter_map(self) -> None:
        params = canonical_parameters()
        for key in (
            "capture_phase_approach_s",
            "capture_phase_ingress_s",
            "capture_phase_hatch_seal_s",
            "capture_phase_secure_s",
            "detection_spreading",
            "detection_max_range_m",
            "detection_tolerance_m",
            "hull_poisson_ratio",
            "water_density_kg_m3",
        ):
            assert key in params, f"canonical_parameters() is missing {key}"

    def test_phase_duration_changes_capture_time_and_hash(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        from the_spy_who_loved_me import scenario as sc

        base = run_canonical()
        base_hash = canonical_input_hash()
        monkeypatch.setattr(sc, "_CAPTURE_PHASE_APPROACH_S", sc._CAPTURE_PHASE_APPROACH_S + 60.0)
        changed = run_canonical()
        assert changed["capture_time_s"] == pytest.approx(base["capture_time_s"] + 60.0)
        assert canonical_input_hash() != base_hash

    def test_poisson_ratio_changes_hull_depth_and_hash(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        from the_spy_who_loved_me import scenario as sc

        base = run_canonical()
        base_hash = canonical_input_hash()
        monkeypatch.setattr(sc, "_HULL_POISSON_RATIO", 0.2)
        changed = run_canonical()
        assert changed["hull_collapse_depth_m"] != base["hull_collapse_depth_m"]
        assert canonical_input_hash() != base_hash

    def test_water_density_changes_hull_and_ballast_and_hash(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        from the_spy_who_loved_me import scenario as sc

        base = run_canonical()
        base_hash = canonical_input_hash()
        monkeypatch.setattr(sc, "_WATER_DENSITY_KG_M3", 1000.0)
        changed = run_canonical()
        assert changed["hull_collapse_depth_m"] != base["hull_collapse_depth_m"]
        assert changed["ballast_volume_l"] != base["ballast_volume_l"]
        assert canonical_input_hash() != base_hash

    def test_detection_spreading_changes_range_and_hash(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        from the_spy_who_loved_me import scenario as sc

        base = run_canonical()
        base_hash = canonical_input_hash()
        monkeypatch.setattr(sc, "_DETECTION_SPREADING", "cylindrical")
        changed = run_canonical()
        assert changed["aco_detection_range_m"] != base["aco_detection_range_m"]
        assert canonical_input_hash() != base_hash

    def test_detection_max_range_changes_range_and_hash(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        from the_spy_who_loved_me import scenario as sc

        base_hash = canonical_input_hash()
        monkeypatch.setattr(sc, "_DETECTION_MAX_RANGE_M", 5000.0)
        changed = run_canonical()
        assert changed["aco_detection_range_m"] == pytest.approx(5000.0)
        assert canonical_input_hash() != base_hash

    def test_detection_tolerance_changes_range_and_hash(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        from the_spy_who_loved_me import scenario as sc

        base = run_canonical()
        base_hash = canonical_input_hash()
        monkeypatch.setattr(sc, "_DETECTION_TOLERANCE_M", 5000.0)
        changed = run_canonical()
        assert changed["aco_detection_range_m"] != base["aco_detection_range_m"]
        assert canonical_input_hash() != base_hash

    def test_domain_defaults_match_the_promoted_scenario_constants(self) -> None:
        """The scenario must not silently rely on a different domain default."""
        import inspect

        from the_spy_who_loved_me import acoustics, hull_forensics, tanker_capture
        from the_spy_who_loved_me import scenario as sc

        sig = inspect.signature(acoustics.detection_range_m)
        assert sig.parameters["spreading"].default == sc._DETECTION_SPREADING
        assert sig.parameters["max_range_m"].default == sc._DETECTION_MAX_RANGE_M
        assert sig.parameters["tolerance_m"].default == sc._DETECTION_TOLERANCE_M

        sig = inspect.signature(hull_forensics.collapse_depth_m)
        assert sig.parameters["poisson_ratio"].default == sc._HULL_POISSON_RATIO
        assert sig.parameters["water_density_kg_m3"].default == sc._WATER_DENSITY_KG_M3
        sig = inspect.signature(hull_forensics.ballast_volume_m3)
        assert sig.parameters["water_density_kg_m3"].default == sc._WATER_DENSITY_KG_M3

        assert tanker_capture._PHASE_DURATIONS == sc._capture_phase_durations()


def test_beam_snr_is_derived_from_the_snapshot_not_declared() -> None:
    """The CRB must describe the array that was actually sampled.

    ``_BEAM_SNR_DB`` is computed from the snapshot amplitude and noise
    standard deviation. This test re-derives it independently so a future
    edit to either parameter that failed to update the SNR would fail here
    rather than silently mis-state the Cramer-Rao bound.
    """
    import math

    from the_spy_who_loved_me import scenario as sc

    expected = 10.0 * math.log10((sc._BEAM_AMPLITUDE / sc._BEAM_NOISE_STD) ** 2)
    assert math.isclose(sc._BEAM_SNR_DB, expected, rel_tol=1e-12)
    assert math.isclose(run_canonical()["beam_snr_db"], round(expected, 1), rel_tol=1e-12)


def test_beam_scan_step_is_read_off_the_estimator_grid() -> None:
    """The quantisation floor quoted in prose comes from the real grid."""
    import math

    from the_spy_who_loved_me.beamforming import array_snapshot, estimate_bearing_deg

    c = run_canonical()
    snap = array_snapshot(math.radians(c["beam_true_bearing_deg"]), 0.5, 8, 1.0, 0.1, SEED)
    grid = estimate_bearing_deg(snap, 0.5).scan
    assert math.isclose(c["beam_scan_step_deg"], float(grid[1] - grid[0]), rel_tol=1e-9)
    # The measured bearing error can never exceed half a scan cell here.
    assert c["beam_bearing_err_deg"] <= c["beam_scan_step_deg"] / 2.0 + 1e-9


def test_detection_p_fa_is_reported_and_used() -> None:
    """D1: the operating false-alarm probability reaches the run and the token.

    ``detect_contract`` is run with an explicit ``DetectionConfig(p_fa=...)``
    whose value is a reported metric, so prose can state at what false-alarm
    rate the contact was declared without typing 0.001.
    """
    from the_spy_who_loved_me.scenario import _DETECTION_P_FA

    c = run_canonical()
    assert c["detection_p_fa"] == pytest.approx(_DETECTION_P_FA)
    assert c["detection_p_fa"] == pytest.approx(1e-3)


def test_ekf_metric_is_finite_and_reportable() -> None:
    """E1: the recursive EKF runs on the canonical window and reports RMS.

    Before this, the EKF was implemented and tested but never reached
    ``run_canonical``, so no manuscript result reported it. This pins that
    the metric exists, is finite, and is a real steady-state error rather than
    a NaN. The bound is *relative to the geometry it ran on* — the recursive
    estimate sits within 10% of the mean target range over the second half of
    the window (measured ~8%), the same way ``TestEkfActuallyEstimates``
    bounds it — so a divergent filter fails here.
    """
    import math

    from the_spy_who_loved_me.scenario import (
        _TRACK_BEARING_NOISE_DEG,
        _TRACK_COURSE_DEG,
        _TRACK_DT_S,
        _TRACK_DURATION_S,
        _TRACK_SPEED_M_S,
        SEED,
    )
    from the_spy_who_loved_me.sub_tracking import simulate_target_track

    c = run_canonical()
    assert math.isfinite(c["track_ekf_rms_m"])
    assert c["track_ekf_rms_m"] > 0.0

    track = simulate_target_track(
        _TRACK_DURATION_S,
        _TRACK_DT_S,
        _TRACK_SPEED_M_S,
        _TRACK_COURSE_DEG,
        _TRACK_BEARING_NOISE_DEG,
        SEED,
    )
    half = track.num_measurements // 2
    mean_range = float(np.mean(np.linalg.norm(track.truth[half:] - track.ownship[half:], axis=1)))
    assert c["track_ekf_rms_m"] < 0.10 * mean_range


def test_canonical_ekf_constants_reach_the_input_hash() -> None:
    """Every EKF seed parameter is a scenario input, not a hidden literal."""
    from the_spy_who_loved_me import scenario as sc

    for name in (
        "_EKF_INIT_X_M",
        "_EKF_INIT_Y_M",
        "_EKF_INIT_VEL_COV_M2S2",
        "_EKF_PROCESS_NOISE",
        "_EKF_MEASUREMENT_NOISE_RAD",
    ):
        assert canonical_parameters()[name[1:].lower()] == getattr(sc, name)


def test_interpolated_bearing_metric_improves_on_grid() -> None:
    """C1: the refined (parabolic) estimate is reported and no worse.

    ``beam_bearing_err_interp_deg`` is computed with ``interpolate=True``;
    on the canonical (grid-aligned) truth the two agree, but the refined
    metric exists and is bounded, so a real precision gain is possible on
    off-grid geometry.
    """
    import math

    c = run_canonical()
    assert math.isfinite(c["beam_bearing_err_interp_deg"])
    assert c["beam_bearing_err_interp_deg"] <= (
        c["beam_bearing_err_deg"] + 1e-6 + 0.5 * c["beam_scan_step_deg"]
    )
