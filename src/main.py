"""Entry point for the Nd isotope reservoir conceptual animation."""

from pathlib import Path

from plotting import create_animation
from simulation import SimulationConfig, initialize_particles, run_simulation


# -----------------------------
# User-facing model parameters
# -----------------------------
N_CAI = 60
N_PROCESSED = 250
N_CI = 300
TRANSPORT_SPEED = 0.035
DIFFUSION_STRENGTH = 0.08
JUPITER_POSITION = 4.0
MAIN_CC_CENTER = 5.0
TRAPPING_PROBABILITY = 0.65
N_FRAMES_STAGE1 = 40
N_FRAMES_STAGE2 = 120
FINAL_HOLD_SECONDS = 4
FPS = 20
OUTPUT_PATH = "outputs/animation.gif"


def main():
    config = SimulationConfig(
        n_cai=N_CAI,
        n_processed=N_PROCESSED,
        n_ci=N_CI,
        transport_speed=TRANSPORT_SPEED,
        diffusion_strength=DIFFUSION_STRENGTH,
        jupiter_position=JUPITER_POSITION,
        main_cc_center=MAIN_CC_CENTER,
        trapping_probability=TRAPPING_PROBABILITY,
        n_frames_stage1=N_FRAMES_STAGE1,
        n_frames_stage2=N_FRAMES_STAGE2,
    )

    particles = initialize_particles(config)
    frames = run_simulation(particles, config)

    output_path = Path(OUTPUT_PATH)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    create_animation(
        frames,
        config,
        output_path,
        fps=FPS,
        final_hold_seconds=FINAL_HOLD_SECONDS,
    )

    print(f"Saved conceptual animation to {output_path}")


if __name__ == "__main__":
    main()
