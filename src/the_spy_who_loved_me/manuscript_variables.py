"""LIPARUS manuscript variable hydration.

Every ``{{TOKEN}}`` in ``docs/manuscript/[0-9]*.md`` resolves through
:func:`generate_variables`, which reads ``docs/manuscript/config.yaml`` plus the
live canonical metrics from :func:`the_spy_who_loved_me.scenario.run_canonical`.
No result number is hand-authored in prose — it flows through this module from
an actual deterministic algorithm run, so the manuscript cannot drift from
the code. Because both the mission adapter and this module consume the same
``run_canonical`` factory, outcome ``results`` and manuscript ``{{TOKEN}}``s
can never disagree.

The consuming orchestrator is ``scripts/z_generate_manuscript_variables.py``
(a thin wrapper); the live cross-reference gate lives in
``tests/test_manuscript_variables.py``.
"""

from __future__ import annotations

import platform
import re
import tomllib
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import yaml

from .scenario import run_canonical

__all__ = [
    "check_metrics",
    "coverage_floor_pct",
    "generate_variables",
    "load_manuscript_config",
    "resolve_manuscript_tree",
]

PACKAGE_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG_PATH = PACKAGE_ROOT / "docs" / "manuscript" / "config.yaml"
DEFAULT_PYPROJECT_PATH = PACKAGE_ROOT / "pyproject.toml"

_TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")

#: Figure links in the authored sections are relative to ``docs/manuscript/``
#: (so they resolve in the source tree). The resolved tree lives one level
#: deeper, directly beside ``output/figures/``, so the render step rewrites
#: the prefix rather than leaving links that resolve nowhere.
_SOURCE_FIGURES_PREFIX = "../../output/figures/"
_RENDERED_FIGURES_PREFIX = "../figures/"

#: Number of discrete domain-concept modules in this package.
NUM_CONCEPT_MODULES = 6


def load_manuscript_config(config_path: str | Path | None = None) -> dict[str, Any]:
    """Load and validate ``docs/manuscript/config.yaml`` (or an explicit path)."""
    path = Path(config_path) if config_path is not None else DEFAULT_CONFIG_PATH
    if not path.is_file():
        raise FileNotFoundError(f"manuscript config not found: {path}")
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    if not isinstance(data, dict):
        raise ValueError(
            f"manuscript config must be a top-level mapping, got {type(data).__name__}"
        )
    return data


def coverage_floor_pct(pyproject_path: str | Path | None = None) -> int:
    """Read the enforced coverage floor from ``[tool.coverage.report]``.

    The manuscript quotes this figure as the coverage gate. Reading it out of
    ``pyproject.toml`` rather than typing it into prose means the claim is
    bound to the gate that CI actually runs: lowering ``fail_under`` rewrites
    the sentence instead of silently making it false.
    """
    path = Path(pyproject_path) if pyproject_path is not None else DEFAULT_PYPROJECT_PATH
    if not path.is_file():
        raise FileNotFoundError(f"pyproject.toml not found: {path}")
    with path.open("rb") as handle:
        data = tomllib.load(handle)
    try:
        value = data["tool"]["coverage"]["report"]["fail_under"]
    except KeyError as exc:
        raise KeyError("pyproject.toml has no [tool.coverage.report] fail_under") from exc
    return int(value)


def check_metrics(metrics: Mapping[str, Any]) -> None:
    """Raise if a canonical metric set is degenerate.

    A pure predicate over an already-computed metric mapping: a contact must
    be detected, the detection range must be finite and positive, and the
    hull must survive its operating depth. Keeping it separate from the run
    is what lets the guard be tested by handing it a real ``run_canonical()``
    dict with one field degraded — no substitution of ``run_canonical``
    itself, and so no dependency replacement in the test suite.
    """
    if not bool(metrics["detected"]):
        raise ValueError("canonical contact was not detected — domain core regression")
    if float(metrics["aco_detection_range_m"]) <= 0.0:
        raise ValueError("canonical detection range is non-positive — domain core regression")
    if not bool(metrics["hull_feasible"]):
        raise ValueError(
            "canonical hull is not feasible at operating depth — domain core regression"
        )


def _canonical_metrics(require_outputs: bool) -> dict[str, Any]:
    """Run the canonical scenario and gate it when ``require_outputs``."""
    metrics = run_canonical()
    if require_outputs:
        check_metrics(metrics)
    return metrics


def generate_variables(
    *, config_path: str | Path | None = None, require_outputs: bool = True
) -> dict[str, str]:
    """Compute the ``{{TOKEN}}`` → value mapping for the manuscript.

    Args:
        config_path: Override for ``docs/manuscript/config.yaml``.
        require_outputs: When True (default), the deterministic canonical
            metrics must be non-degenerate — a strict gate so the manuscript
            never renders with placeholder numbers.
    """
    config = load_manuscript_config(config_path)
    paper = config.get("paper", {})
    if not isinstance(paper, dict):
        raise ValueError("manuscript config 'paper' section must be a mapping")

    c = _canonical_metrics(require_outputs)

    return {
        "LIPARUS_IDENTITY": "THE_SPY_WHO_LOVED_ME",
        "LIPARUS_CODENAME": "LIPARUS",
        "LIPARUS_TITLE": str(paper.get("title", "")),
        "LIPARUS_SUBTITLE": str(paper.get("subtitle", "")),
        "LIPARUS_VERSION": str(paper.get("version", "")),
        "LIPARUS_DATE": str(paper.get("date", "")),
        "NUM_CONCEPT_MODULES": str(NUM_CONCEPT_MODULES),
        "COVERAGE_FLOOR_PCT": str(coverage_floor_pct()),
        # The one environment-dependent token. It is not wall-clock — the
        # value is fixed for a given interpreter — but it does mean the
        # persisted variable map is byte-identical *per interpreter* rather
        # than universally. A ``GENERATION_TIMESTAMP`` token used to sit here
        # and made every regeneration differ; it was removed because nothing
        # in the manuscript consumed it and it falsified the determinism
        # claim in ``docs/manuscript/06_reproducibility.md``.
        "PYTHON_VERSION": platform.python_version(),
        # sub_tracking — detection
        "DETECTED": "yes" if c["detected"] else "no",
        "DETECTION_MARGIN_DB": f"{c['detection_margin_db']:.1f}",
        "DETECTION_P_FA": f"{c['detection_p_fa']:.3f}",
        # sub_tracking — batch TMA + recursive EKF
        "SUB_NUM_BEARINGS": str(c["track_num_bearings"]),
        "SUB_TRACK_EKF_RMS_M": f"{c['track_ekf_rms_m']:.1f}",
        "SUB_TRACK_POS_ERR_M": f"{c['track_pos_err_m']:.1f}",
        "SUB_TRACK_VEL_ERR_M_S": f"{c['track_vel_err_m_s']:.1f}",
        "SUB_TRACK_DURATION_S": f"{c['track_duration_s']:.0f}",
        "SUB_TRACK_DT_S": f"{c['track_dt_s']:.0f}",
        "SUB_TRACK_SPEED_M_S": f"{c['track_speed_m_s']:.0f}",
        "SUB_TRACK_COURSE_DEG": f"{c['track_course_deg']:.0f}",
        "SUB_TRACK_RANGE0_M": f"{c['track_range0_m']:.0f}",
        "SUB_TRACK_BEARING_NOISE_DEG": f"{c['track_bearing_noise_deg']:.1f}",
        # tanker_capture
        "TANKER_HOLD_LENGTH_M": f"{c['tanker_hold_length_m']:.0f}",
        "TANKER_MOUTH_WIDTH_M": f"{c['tanker_mouth_width_m']:.0f}",
        "TANKER_MOUTH_HEIGHT_M": f"{c['tanker_mouth_height_m']:.0f}",
        "TANKER_CLEARANCE_M": f"{c['tanker_clearance_m']:.1f}",
        "TANKER_SUB_LENGTH_M": f"{c['tanker_sub_length_m']:.0f}",
        # A declared schedule sum, not a measurement — see 03_results.md.
        "TANKER_CAPTURE_TIME_S": f"{c['capture_time_s']:.0f}",
        "TANKER_PHASES_RUN": str(c["capture_phases_run"]),
        "TANKER_STOWAGE": str(c["capture_stowage"]),
        # vehicle_forensics
        "FORENSICS_SCORE": f"{c['forensics_score']:.2f}",
        "FORENSICS_CLASS": str(c["forensics_class"]),
        "FORENSICS_MISSING_CRITICAL": str(c["forensics_missing_critical"]),
        "VEHICLE_DRY_MASS_KG": f"{c['vehicle_dry_mass_kg']:.0f}",
        "VEHICLE_DISPLACEMENT_M3": f"{c['vehicle_displacement_m3']:.1f}",
        # acoustics
        "ACO_ABSORPTION_DB_KM": f"{c['aco_absorption_db_km']:.4f}",
        "ACO_SOUND_SPEED_M_S": f"{c['aco_sound_speed_m_s']:.0f}",
        "ACO_DETECTION_RANGE_M": f"{c['aco_detection_range_m']:.0f}",
        "ACO_FOM_DB": f"{c['aco_fom_db']:.0f}",
        "ACO_FREQ_HZ": f"{c['aco_freq_hz']:.0f}",
        "ACO_SOURCE_LEVEL_DB": f"{c['aco_source_level_db']:.0f}",
        "ACO_NOISE_LEVEL_DB": f"{c['aco_noise_level_db']:.0f}",
        "ACO_DIRECTIVITY_DB": f"{c['aco_directivity_db']:.0f}",
        "ACO_DETECTION_THRESHOLD_DB": f"{c['aco_detection_threshold_db']:.0f}",
        "ACO_TEMP_C": f"{c['aco_temp_c']:.0f}",
        "ACO_SALINITY_PSU": f"{c['aco_salinity_psu']:.0f}",
        # beamforming
        "BEAM_NUM_ELEMENTS": str(c["beam_num_elements"]),
        "BEAM_TRUE_BEARING_DEG": f"{c['beam_true_bearing_deg']:.0f}",
        "BEAM_ESTIMATE_DEG": f"{c['beam_estimate_deg']:.1f}",
        "BEAM_BEARING_ERR_DEG": f"{c['beam_bearing_err_deg']:.1f}",
        "BEAM_BEARING_ERR_INTERP_DEG": f"{c['beam_bearing_err_interp_deg']:.3f}",
        "BEAM_ESTIMATE_INTERP_DEG": f"{c['beam_estimate_interp_deg']:.2f}",
        "BEAM_CRB_DEG": f"{c['beam_crb_deg']:.2f}",
        "BEAM_SNR_DB": f"{c['beam_snr_db']:.0f}",
        "BEAM_SCAN_STEP_DEG": f"{c['beam_scan_step_deg']:.1f}",
        "BEAM_QUANTISATION_FLOOR_DEG": f"{0.5 * float(c['beam_scan_step_deg']):.2f}",
        # hull_forensics
        "HULL_COLLAPSE_DEPTH_M": f"{c['hull_collapse_depth_m']:.0f}",
        "HULL_OPERATING_DEPTH_M": f"{c['hull_operating_depth_m']:.0f}",
        "HULL_SAFETY_FACTOR": f"{c['hull_safety_factor']:.2f}",
        "HULL_FEASIBLE": "yes" if c["hull_feasible"] else "no",
        "HULL_RADIUS_M": f"{c['hull_radius_m']:.1f}",
        "HULL_THICKNESS_MM": f"{c['hull_thickness_mm']:.0f}",
        "HULL_YIELD_MPA": f"{c['hull_yield_mpa']:.0f}",
        "BALLAST_VOLUME_L": f"{c['ballast_volume_l']:.0f}",
    }


def resolve_manuscript_tree(
    variables: dict[str, str],
    *,
    manuscript_dir: str | Path | None = None,
    output_dir: str | Path | None = None,
    strict: bool = True,
) -> tuple[Path, list[str]]:
    """Copy each manuscript section to ``output/manuscript/``, substituting tokens.

    Only ``NN_*.md`` section files are copied. In strict mode any leftover
    ``{{TOKEN}}`` fails so the manuscript can never render with raw braces.
    """
    manuscript_dir = (
        Path(manuscript_dir) if manuscript_dir is not None else PACKAGE_ROOT / "docs" / "manuscript"
    )
    output_dir = (
        Path(output_dir) if output_dir is not None else PACKAGE_ROOT / "output" / "manuscript"
    )
    resolved: list[str] = []
    for source in sorted(manuscript_dir.glob("[0-9][0-9]_*.md")):
        text = source.read_text(encoding="utf-8")
        for token, value in variables.items():
            text = text.replace("{{" + token + "}}", value)
        text = text.replace(_SOURCE_FIGURES_PREFIX, _RENDERED_FIGURES_PREFIX)
        unresolved = sorted(set(_TOKEN_RE.findall(text)))
        if unresolved and strict:
            raise ValueError(f"unresolved manuscript tokens in {source.name}: {unresolved}")
        output_dir.mkdir(parents=True, exist_ok=True)
        (output_dir / source.name).write_text(text, encoding="utf-8")
        resolved.append(source.name)
    return output_dir, resolved
