# Model Description

This project visualizes a schematic two-stage Nd isotope reservoir model. It is
intended as a conceptual figure animation, not as a quantitative astrophysical
disk-evolution simulation.

## Stage 1: Initial Reservoir Structure

### CAI Source Near the Sun

CAI particles represent high-temperature material formed extremely close to the
Sun. In the animation, the CAI source region is initialized near:

```text
x = 0.3-1.0 AU
```

This inner-hot source region is visually highlighted as the origin of the later
ejection plume.

### Processed Matrix in the Inner Disk

Processed matrix particles are initialized across much of the inner disk:

```text
x = 0.8-4.0 AU
```

This material is not concentrated only at the Sun. Most processed matrix remains
inside Jupiter in the final NC reservoir, while a smaller fraction is carried
outward with the CAI-rich plume.

### CI-like Matrix in the Outer Disk

CI-like matrix particles are initialized outside Jupiter:

```text
x = 5.0-9.0 AU
```

These particles are shown in blue and remain mostly in the outer disk.

## Stage 2: Ballistic CAI-rich Ejection

The second stage represents a schematic, violent outward ejection of CAI-rich
inner-hot material. The ejection strength decays rapidly with distance from the
Sun, so the innermost material is affected most strongly.

The particle motion is visualized as a ballistic plume:

```text
launch -> rise -> cross Jupiter -> fall back toward the disk
```

The animation intentionally uses strong vertical velocities to make the plume
look like a volcanic eruption, geyser, fountain, or slingshot launch. It is not
meant to represent a calibrated dynamical trajectory.

## Jupiter and Pressure-bump Settling

Jupiter is represented as a pressure-bump / accumulation region near:

```text
x = 4.0 AU
```

Some CAI-rich material crosses Jupiter and falls back toward the disk outside
Jupiter. A weak schematic attraction concentrates part of this material near:

```text
MAIN_CC_CENTER = 5.0 AU
```

This produces a main-CC reservoir just outside Jupiter.

## Reservoir Interpretation

The final frame highlights three schematic reservoirs:

- **NC reservoir**: inside Jupiter, dominated by residual processed matrix with
  some residual CAIs.
- **main-CC reservoir**: just outside Jupiter, enriched in fallen CAI-rich ejecta
  plus transported processed matrix.
- **CI-like reservoir**: farther outside, dominated by CI-like matrix.

All particle trajectories, transport strengths, and reservoir boundaries are
schematic. They are chosen to communicate the conceptual model visually, not to
solve or reproduce a quantitative disk-evolution model.
