# Weisweiler

> **Work in progress.** The model in this folder is an outdated demonstration
> model. An updated Weisweiler model based on new data is in preparation and will
> replace it.

Small demonstration model of the Carboniferous and Devonian units at Weisweiler:
one stratigraphic group of six formations, built from a
handful of surface points and orientations, followed by meshing. There are no faults,
wells or simulation yet.

| Script | Model |
|---|---|
| `Weisweiler_mini_model.py` | Mini model: one stratigraphic group, no faults; implicit mesh |

## Running

Set up WBGeo as described in the [main README](../README.md), then run the model
script:

```bash
python Weisweiler/Weisweiler_mini_model.py
```

## Directory structure

| Path | Contents |
|---|---|
| `Weisweiler_mini_model.py` | Model script: run this |
| `input_data/mini_surface_points.csv`, `input_data/mini_orientations.csv` | Surface points and orientations of the mini model |

## Workflow and current state

### 1. Data preparation

The input data are stored as CSV files; there are no data preparation scripts for
this model. The coordinates are not properly georeferenced: X holds the northing and Y the
UTM zone 32N easting with the zone number in front (e.g. 32305176).

**Open:** prepare the input data of the updated model, georeferenced in UTM 32N,
with the preparation steps stored here as for Kleinzeche.

### 2. Structural model

One stratigraphic group (BreitgangFM, KrebsTraufeFM, WilhelmineFM,
ObererKohlenkalkGP, MittlererKohlenkalkGP, CondrozGP) on a regular grid, interpolated
with Universal Co-Kriging. The faults of the area are not included.

**Open:** build the updated model, including the faults.

### 3. Meshing

The implicit mesh works. The unstructured mesh currently fails for this model with a
GMSH error ("PLC Error: A segment and a facet intersect") and is commented out in the
script. The structured explicit mesh is not available, because the layers do not
extend across the whole model.

**Open:** mesh the updated model with the unstructured mesher.

### 4. Simulation

No simulation has been set up.

**Open:** set up a simulation for the updated model.
