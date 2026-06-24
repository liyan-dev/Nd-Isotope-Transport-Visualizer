# Nd-Isotope-Transport-Visualizer

A lightweight Python project for generating a paper-figure-style animation of a
two-stage Nd isotope reservoir model in the early Solar System.

This animation is a conceptual scientific visualization inspired by early Solar
System transport models, not a quantitative astrophysical simulation.

The visualization is designed for presentations, discussion figures, and
conceptual communication. It uses schematic particles rather than a physically
calibrated disk-evolution calculation.

![Example animation](examples/animation.gif)

## Scientific Background

The animation illustrates a two-stage conceptual model for the formation of
distinct meteoritic reservoirs:

- **Stage 1: Early thermal processing**
  - CAIs form extremely close to the Sun.
  - Processed matrix occupies much of the inner disk.
  - CI-like matrix remains in the outer disk beyond Jupiter.

- **Stage 2: Ballistic CAI-rich ejection and reservoir formation**
  - CAI-rich inner-hot material is launched outward in a schematic ballistic
    plume.
  - Some ejected material crosses Jupiter's region.
  - A pressure bump near Jupiter concentrates material just outside Jupiter.
  - The final particle distribution is interpreted as NC, main-CC, and CI-like
    reservoirs.

Conceptually, the animation is closer to a volcanic plume, geyser, fountain, or
slingshot launch than to uniform radial drift.

## Installation

Create a Python environment, then install the dependencies:

```bash
pip install -r requirements.txt
```

## Run

From the project root:

```bash
python src/main.py
```

By default, the generated GIF is written to:

```text
outputs/animation.gif
```

The repository also includes a pre-rendered example:

```text
examples/animation.gif
```

## Main Parameters

The main tunable parameters are defined near the top of `src/main.py`, including
particle counts, Jupiter position, main-CC accumulation center, animation length,
FPS, and final hold duration.

## Notes

This is not a numerical model of disk turbulence, gas drag, orbital dynamics, or
mass conservation. All trajectories and reservoir boundaries are schematic and
chosen for visual clarity.
