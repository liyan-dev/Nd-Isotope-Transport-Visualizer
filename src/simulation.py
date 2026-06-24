"""Simple particle model for a conceptual Nd isotope reservoir visualization.

This module intentionally uses schematic rules rather than quantitative
astrophysical disk evolution.
"""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class SimulationConfig:
    n_cai: int
    n_processed: int
    n_ci: int
    transport_speed: float
    diffusion_strength: float
    jupiter_position: float
    main_cc_center: float
    trapping_probability: float
    n_frames_stage1: int
    n_frames_stage2: int
    seed: int = 7
    barrier_half_width: float = 0.22
    main_cc_half_width: float = 0.55
    x_min: float = 0.0
    x_max: float = 10.0
    y_spread: float = 3.15


def _make_particle_group(rng, n, x_low, x_high, config):
    x = rng.uniform(x_low, x_high, n)
    return {
        "x": x,
        "initial_x": x.copy(),
        "y": rng.normal(0.0, 0.16, n),
        "speed": rng.uniform(0.35, 1.35, n),
        "crossed_jupiter": np.zeros(n, dtype=bool),
        "ejected": np.zeros(n, dtype=bool),
        "landed": np.zeros(n, dtype=bool),
        "launch_start_x": np.full(n, np.nan),
        "launch_start_y": np.full(n, np.nan),
        "launch_target_x": np.full(n, np.nan),
        "launch_target_y": np.full(n, np.nan),
        "launch_vx": np.full(n, np.nan),
        "launch_vy": np.full(n, np.nan),
        "flight_duration": np.full(n, np.nan),
        "deposit_anchor": np.full(n, np.nan),
        "deposit_y_anchor": np.full(n, np.nan),
        "phase": rng.uniform(0.0, 2.0 * np.pi, n),
        "trapped": np.zeros(n, dtype=bool),
    }


def initialize_particles(config):
    """Initialize CAI, processed matrix, and CI-like matrix particles."""
    rng = np.random.default_rng(config.seed)
    return {
        "cai": _make_particle_group(rng, config.n_cai, 0.3, 1.0, config),
        "processed": _make_particle_group(rng, config.n_processed, 0.8, 4.0, config),
        "ci": _make_particle_group(rng, config.n_ci, 5.0, 9.0, config),
        "rng": rng,
    }


def _snapshot(particles, stage, frame_index, final=False):
    return {
        "stage": stage,
        "frame_index": frame_index,
        "final": final,
        "cai": {
            "x": particles["cai"]["x"].copy(),
            "y": particles["cai"]["y"].copy(),
            "trapped": particles["cai"]["trapped"].copy(),
        },
        "processed": {
            "x": particles["processed"]["x"].copy(),
            "y": particles["processed"]["y"].copy(),
            "trapped": particles["processed"]["trapped"].copy(),
        },
        "ci": {
            "x": particles["ci"]["x"].copy(),
            "y": particles["ci"]["y"].copy(),
            "trapped": particles["ci"]["trapped"].copy(),
        },
    }


def _jitter_y(rng, group, scale, config):
    group["y"] += rng.normal(0.0, scale, group["y"].size)
    group["y"] = np.clip(group["y"], -config.y_spread, config.y_spread)


def _stage1_update(particles, config):
    rng = particles["rng"]
    for name in ("cai", "processed", "ci"):
        group = particles[name]
        group["x"] += rng.normal(0.0, 0.01, group["x"].size)
        _jitter_y(rng, group, 0.012, config)
        group["x"] = np.clip(group["x"], config.x_min, config.x_max)


def _ejection_strength(x):
    """Distance-decaying source strength for the schematic ejection event."""
    strength = np.zeros_like(x)
    strength[x <= 1.0] = 1.0

    moderate = (x > 1.0) & (x <= 2.0)
    strength[moderate] = 0.35 + 0.45 * (2.0 - x[moderate])

    weak = (x > 2.0) & (x <= 4.0)
    strength[weak] = 0.05 + 0.2 * (4.0 - x[weak]) / 2.0
    return strength


def _launch_group(group, rng, config, kind):
    # Conceptual "slingshot ejection" visualization:
    # a CAI-rich, Sun-proximal source receives a strong outward kick. The kick
    # decays rapidly with heliocentric distance, so most processed matrix in the
    # broader inner disk remains inside Jupiter. This is not a quantitative
    # physical model.
    strength = _ejection_strength(group["initial_x"])
    if kind == "cai":
        probability = np.clip(0.78 + 0.22 * strength, 0.0, 1.0)
    else:
        probability = np.clip(0.08 + 0.55 * strength, 0.0, 0.72)

    ejected = rng.random(group["x"].size) < probability
    group["ejected"][ejected] = True
    group["crossed_jupiter"][ejected] = True

    if ejected.any():
        launch_target = rng.uniform(4.5, 6.0, ejected.sum())
        plume_width = rng.normal(0.0, 0.22 + 0.16 * (1.0 - strength[ejected]), ejected.sum())
        target_x = launch_target + plume_width
        target_y = rng.normal(0.0, 0.18, ejected.sum())
        duration = rng.uniform(42.0, 62.0, ejected.sum())
        direction = rng.choice([-1.0, 1.0], ejected.sum())
        vertical_speed = direction * rng.uniform(0.15, 0.35, ejected.sum())
        group["launch_start_x"][ejected] = group["x"][ejected]
        group["launch_start_y"][ejected] = group["y"][ejected]
        group["launch_target_x"][ejected] = target_x
        group["launch_target_y"][ejected] = target_y
        group["launch_vx"][ejected] = (target_x - group["x"][ejected]) / duration
        group["launch_vy"][ejected] = vertical_speed
        group["flight_duration"][ejected] = duration

        settle_probability = config.trapping_probability + (0.18 if kind == "cai" else 0.0)
        settles = (rng.random(group["x"].size) < np.clip(settle_probability, 0.0, 0.95)) & ejected
        group["trapped"][settles] = True
        group["deposit_anchor"][settles] = rng.uniform(
            config.main_cc_center - config.main_cc_half_width * 0.65,
            config.main_cc_center + config.main_cc_half_width * 0.65,
            settles.sum(),
        )
        group["deposit_y_anchor"][settles] = rng.normal(
            0.0,
            0.18,
            settles.sum(),
        )


def _evolve_ejected_group(group, rng, config, frame_index):
    ejected = group["ejected"]
    not_ejected = ~ejected
    flight_time = np.minimum(frame_index, group["flight_duration"])
    launching = ejected & (frame_index < group["flight_duration"])
    just_landed = ejected & ~group["landed"] & (frame_index >= group["flight_duration"])

    if not_ejected.any():
        group["x"][not_ejected] += rng.normal(0.0, config.diffusion_strength * 0.16, not_ejected.sum())

    if launching.any():
        t = flight_time[launching]
        x0 = group["launch_start_x"][launching]
        y0 = group["launch_start_y"][launching]
        xt = group["launch_target_x"][launching]
        yt = group["launch_target_y"][launching]
        vx = group["launch_vx"][launching]
        vy = group["launch_vy"][launching]
        duration = group["flight_duration"][launching]
        acceleration = 2.0 * (yt - y0 - vy * duration) / duration**2
        group["x"][launching] = (
            x0
            + vx * t
            + rng.normal(0.0, 0.018, launching.sum())
        )
        group["y"][launching] = (
            y0
            + vy * t
            + 0.5 * acceleration * t**2
            + rng.normal(0.0, 0.018, launching.sum())
        )

    if just_landed.any():
        group["x"][just_landed] = group["launch_target_x"][just_landed]
        group["y"][just_landed] = group["launch_target_y"][just_landed]
        group["landed"][just_landed] = True

    plume = group["landed"] & ~group["trapped"]
    if plume.any():
        pull_to_plume = (5.35 - group["x"][plume]) * 0.025
        group["x"][plume] += pull_to_plume + rng.normal(0.0, config.diffusion_strength * 0.42, plume.sum())
        plume_progress = np.clip((frame_index - group["flight_duration"][plume]) / 52.0, 0.0, 1.0)
        plume_damping = 0.07 + 0.2 * plume_progress
        group["y"][plume] += -plume_damping * group["y"][plume] + rng.normal(0.0, 0.018, plume.sum())

    settling = group["trapped"] & group["landed"]
    if settling.any():
        anchor = group["deposit_anchor"][settling]
        restoring_force = (anchor - group["x"][settling]) * 0.09
        swirl = rng.normal(0.0, config.diffusion_strength * 0.45, settling.sum())
        group["x"][settling] += restoring_force + swirl

        y_anchor = group["deposit_y_anchor"][settling]
        curl = 0.018 * np.sin(group["phase"][settling] + group["x"][settling] * 4.0)
        settling_progress = np.clip((frame_index - group["flight_duration"][settling]) / 52.0, 0.0, 1.0)
        damping = 0.16 + 0.22 * settling_progress
        group["y"][settling] += (y_anchor - group["y"][settling]) * damping + curl * (1.0 - settling_progress)
        group["x"][settling] = np.clip(group["x"][settling], 4.45, 5.65)

    group["x"] = np.clip(group["x"], config.x_min, config.x_max)
    group["y"] = np.clip(group["y"], -config.y_spread, config.y_spread)


def _stage2_update(particles, config, frame_index):
    rng = particles["rng"]
    if frame_index == 0:
        _launch_group(particles["cai"], rng, config, "cai")
        _launch_group(particles["processed"], rng, config, "processed")

    _evolve_ejected_group(particles["cai"], rng, config, frame_index)
    _evolve_ejected_group(particles["processed"], rng, config, frame_index)

    ci = particles["ci"]
    ci["x"] += rng.normal(0.0, config.diffusion_strength * 0.18, ci["x"].size)
    ci["x"] = np.clip(ci["x"], 5.0, config.x_max)
    _jitter_y(rng, ci, 0.01, config)


def run_simulation(particles, config):
    """Return animation frame snapshots for Stage 1 and Stage 2."""
    frames = []

    for frame_index in range(config.n_frames_stage1):
        if frame_index > 0:
            _stage1_update(particles, config)
        frames.append(_snapshot(particles, "Stage 1: Early thermal processing", frame_index))

    for frame_index in range(config.n_frames_stage2):
        _stage2_update(particles, config, frame_index)
        final = frame_index == config.n_frames_stage2 - 1
        frames.append(
            _snapshot(
                particles,
                "Stage 2: CAI-rich inner-hot ejection\nand outer-side accumulation",
                frame_index,
                final=final,
            )
        )

    return frames
