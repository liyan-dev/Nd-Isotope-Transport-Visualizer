"""Matplotlib rendering for the conceptual Nd isotope reservoir animation."""

import os
from pathlib import Path

os.environ.setdefault("MPLBACKEND", "Agg")
os.environ.setdefault("MPLCONFIGDIR", str(Path(".matplotlib").resolve()))

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import FancyArrowPatch


TITLE = (
    "Two-stage Nd isotope reservoir model\n"
    "Conceptual visualization, not a quantitative disk-evolution simulation."
)


def _setup_axes(ax, config):
    ax.set_xlim(config.x_min, config.x_max)
    ax.set_ylim(-3.35, 3.35)
    ax.set_facecolor("white")
    ax.set_yticks([])
    ax.set_xlabel("Schematic heliocentric distance (AU)", fontsize=11)
    ax.set_title(TITLE, fontsize=13, pad=14)

    for side in ("left", "right", "top"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color("0.35")
    ax.tick_params(axis="x", colors="0.25", labelsize=10)


def _draw_reservoir_regions(ax):
    regions = [
        (0.5, 3.8, "NC reservoir", "seagreen", 2.15),
        (4.3, 5.7, "main-CC reservoir", "mediumpurple", 1.58),
        (6.0, 9.5, "CI-like reservoir", "dodgerblue", 2.15),
    ]
    for x0, x1, label, color, label_y in regions:
        ax.axvspan(x0, x1, color=color, alpha=0.1, lw=0, zorder=0)
        ax.plot([x0, x1], [-2.72, -2.72], color=color, lw=2.0, alpha=0.85, zorder=3)
        ax.plot([x0, x0], [-2.82, -2.62], color=color, lw=2.0, alpha=0.85, zorder=3)
        ax.plot([x1, x1], [-2.82, -2.62], color=color, lw=2.0, alpha=0.85, zorder=3)
        ax.text(
            (x0 + x1) / 2.0,
            label_y,
            label,
            ha="center",
            va="center",
            fontsize=11,
            weight="bold",
            color=color,
            bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.78, "pad": 2.0},
            zorder=4,
        )


def _draw_static_context(ax, config, show_reservoir_labels=False):
    ax.axhline(0.0, color="0.88", lw=12, zorder=0)
    ax.axhline(0.0, color="0.75", lw=1.2, zorder=0)
    ax.axvspan(0.3, 1.0, color="crimson", alpha=0.05, lw=0, zorder=0)

    left = config.jupiter_position - config.barrier_half_width
    right = config.jupiter_position + config.barrier_half_width
    ax.axvspan(left, right, color="gold", alpha=0.28, lw=0, zorder=0)
    ax.axvline(config.jupiter_position, color="goldenrod", lw=1.3, alpha=0.75, zorder=1)

    if show_reservoir_labels:
        _draw_reservoir_regions(ax)

    ax.scatter([0.18], [0.0], s=900, color="orange", edgecolor="darkorange", zorder=4)
    ax.text(0.18, -1.28, "Sun", ha="center", va="top", fontsize=10, color="0.2")

    ax.scatter(
        [config.jupiter_position],
        [1.72],
        s=150,
        color="goldenrod",
        edgecolor="saddlebrown",
        linewidth=1.1,
        zorder=5,
    )
    ax.text(
        config.jupiter_position,
        2.0,
        "Jupiter /\npressure bump",
        ha="center",
        va="bottom",
        fontsize=9.5,
        color="0.2",
    )

    arrows = [
        ((0.55, 0.08), (5.2, 0.42), 0.45, 3.0),
        ((0.62, -0.02), (5.35, -0.55), -0.45, 2.8),
        ((0.72, 0.0), (5.75, 0.05), 0.22, 2.3),
    ]
    for start, end, curve, width in arrows:
        arrow = FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            connectionstyle=f"arc3,rad={curve}",
            mutation_scale=18,
            linewidth=width,
            color="0.25",
            alpha=0.5,
            zorder=1,
        )
        ax.add_patch(arrow)
    ax.text(
        2.45,
        2.35,
        "ballistic CAI-rich ejection plume",
        ha="center",
        fontsize=9.5,
        color="0.25",
        bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.72, "pad": 1.5},
    )
    ax.text(
        0.65,
        -1.85,
        "CAI source",
        ha="center",
        fontsize=9.2,
        color="crimson",
    )

    settling_arrow = FancyArrowPatch(
        (5.95, 0.62),
        (5.08, 0.08),
        arrowstyle="-|>",
        connectionstyle="arc3,rad=-0.38",
        mutation_scale=14,
        linewidth=1.5,
        color="0.25",
        alpha=0.48,
        zorder=1,
    )
    ax.add_patch(settling_arrow)


def _draw_particles(ax, frame):
    ax.scatter(
        frame["processed"]["x"],
        frame["processed"]["y"],
        s=18,
        color="gray",
        alpha=0.62,
        edgecolors="none",
        label="processed matrix",
        zorder=2,
    )
    ax.scatter(
        frame["ci"]["x"],
        frame["ci"]["y"],
        s=18,
        color="dodgerblue",
        alpha=0.68,
        edgecolors="none",
        label="CI-like matrix",
        zorder=2,
    )
    ax.scatter(
        frame["cai"]["x"],
        frame["cai"]["y"],
        s=34,
        color="crimson",
        alpha=0.9,
        edgecolors="white",
        linewidth=0.35,
        label="CAI",
        zorder=3,
    )


def create_animation(frames, config, output_path, fps=20, final_hold_seconds=4):
    """Create and save the animation as a GIF."""
    fig, ax = plt.subplots(figsize=(11, 5.6), dpi=130)
    hold_frames = int(final_hold_seconds * fps)
    animation_frames = frames + [frames[-1]] * hold_frames

    def update(i):
        ax.clear()
        frame = animation_frames[i]
        show_reservoir_labels = (
            frame["stage"].startswith("Stage 2")
            and frame["frame_index"] >= config.n_frames_stage2 * 0.55
        ) or frame["final"]
        _setup_axes(ax, config)
        _draw_static_context(ax, config, show_reservoir_labels=show_reservoir_labels)
        _draw_particles(ax, frame)
        ax.text(
            0.02,
            0.92,
            frame["stage"],
            transform=ax.transAxes,
            ha="left",
            va="top",
            fontsize=11,
            weight="bold",
            color="0.15",
            bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.8, "pad": 2.5},
        )
        ax.legend(
            loc="upper right",
            frameon=False,
            fontsize=9.5,
            markerscale=1.2,
            handletextpad=0.4,
        )
        return ax.collections

    animation = FuncAnimation(fig, update, frames=len(animation_frames), interval=1000 / fps, blit=False)
    writer = PillowWriter(fps=fps)
    animation.save(output_path, writer=writer)
    plt.close(fig)
