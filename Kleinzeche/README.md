# Kleinzeche

Small shallow site model built from two geological cross-sections (Profile A and
Profile B) and borehole data: a stratigraphic model with one fault (Fault-1),
followed by meshing and, for the simple model, a GOLEM simulation of a heat storage
test. Coordinates are UTM zone 32N (WGS84), elevations in metres
above sea level.

There are two models:

| Script | Model |
|---|---|
| `Kleinzeche_simple_model.py` | 2.5D model from Profile A only, extruded along strike; unstructured mesh with the wells; GOLEM simulation of a 90-day heat storage test |
| `Kleinzeche_full_model.py` | Full model from Profiles A and B, incl. the Clay/Coal units below; unstructured mesh; no simulation yet |

Both scripts compute the fault model and the structural model, show them in 2D and
3D together with the section images and the borehole trajectories, and then mesh
the result. The simple model then runs the simulation (see below).

## Running

Set up WBGeo as described in the [main README](../README.md), then run one of the
model scripts:

```bash
python Kleinzeche/Kleinzeche_simple_model.py
```

The model scripts only read the files in `input_data/`. You do not need to run the
data preparation below.

## Directory structure

| Path | Contents |
|---|---|
| `Kleinzeche_simple_model.py`, `Kleinzeche_full_model.py` | Model scripts: run these |
| `input_data/` | Model input, written by data preparation step 3 |
| `input_data/simple_*.csv`, `input_data/full_*.csv` | Surface points and orientations of the two models |
| `input_data/fault1_*.csv` | Fault-1 (shared by both models) |
| `input_data/engineering_objects/` | Well trajectories for meshing (MP1, MO1, drift) |
| `input_data/simulation/kleinzeche_simple_heat_storage.i` | GOLEM input of the simple model: physics, materials per mesh block, output |
| `input_data/simulation/auxiliary/` | Injection schedule (staged as `files/` for GOLEM) |
| `data_preparation/step1_*.py` ... `step3_*.py` | How `input_data/` was made from the sections (see below) |
| `data_preparation/kleinzeche_shared.py` | Shared paths, borehole coordinates, colours, georeferencing |
| `data_preparation/source_data/` | Original data: section images (`Kleinzeche_profile_A.png`, `Kleinzeche_profile_B.png`), formation tops in the boreholes (`borehole_formation_tops.csv`), satellite image for the overview plot |
| `data_preparation/picks/` | Hand-made picks on the section images: borehole positions (`marker_pixels.json`), formation contacts (`section_picks.json`) |

## Workflow and current state

### 1. Data preparation

> **Only needed to change the input data.** The model scripts read the finished
> files in `input_data/`; skip this step to run the models.

The model input was derived from the section images in three steps. The results of
every step are stored in this repository.

1. **`step1_georeference_sections.py`**: georeferences the two section images using
   the borehole positions marked on them (`picks/marker_pixels.json`) and shows
   sections, boreholes and satellite image together in 3D. Downloading the
   satellite image again needs `pip install contextily pyproj`.
2. **`step2_pick_section_contacts.py`**: interactive picking of the formation
   contacts on the section images (`picks/section_picks.json`).
3. **`step3_prepare_input_data.py`**: turns the picks and borehole data into the
   model input in `input_data/` (fault plane fit, true dip from Profile B, the 2.5D
   extension of the simple model).

Re-running the steps does not overwrite existing picks: step 1 asks for the
borehole markers only if `marker_pixels.json` is missing or incomplete, and step 2
skips every formation that is already picked (delete its entry to pick it again).
Step 3 reproduces the stored `input_data/` exactly as long as the picks are
unchanged.

**Open:** none at the moment.

### 2. Structural model

Both scripts build the fault model of Fault-1 and the stratigraphic model on a
regular grid and plot them together with the section images and the boreholes.
The simple model uses the Profile A picks only, extruded along strike; the full
model uses both profiles and includes the Clay/Coal units below. Both models use the
picked data unchanged (an earlier version of the full model shifted some surface
points to work around a meshing error; this is no longer needed).

**Open:** review the full model against the sections and boreholes, in particular the
Clay/Coal units in the hanging wall.

### 3. Meshing

Both models use the unstructured mesher.

- **Simple model:** wells MP1 and MO1 and the drift between them are embedded, with
  finer elements around the wells (about 404,000 tetrahedra).
- **Full model:** no wells yet; `mesh_size=2.5` meshes in about 1.5 minutes. The mesh
  box is the structural grid, cut at the ground surface (z = 125 m). Keep the box
  within the structural grid: where it reaches past the surfaces, the units are not
  separated.

**Open:**
- Decide on the mesh resolution.
- Optional: add more engineering objects to reflect the mine structure better.

### 4. Simulation

The last part of `Kleinzeche_simple_model.py` simulates a seasonal heat storage test
with GOLEM (thermo-hydraulic): water is pumped from well MP1 into well MO1
(`constant_rate = 3` in the GOLEM input, both at z = 69 m) for 90 days while the injection point is held at 40 °C, and the
model runs on until 2 years to show the recovery. The model box is the structural
model grid (ground surface at z = 125 m); the boundaries keep the hydrostatic pressure
and the geothermal gradient.

- The physics is a hand-written GOLEM input file (`input_data/simulation/`), run as a
  custom problem on the WBGeo mesh. It refers to the mesh blocks by number (1–9 rock
  units from the bottom up, 10–11 Fault-1, 12–14 wells and drift). If you change the
  model or the wells, check the assignment with `plot_builder_materials` before running.
- Needs Docker with the GOLEM image. A full run takes a few hours on 4 cores and
  writes several GB of results.
- The setup reproduces the mesh of the earlier presentation run; a complete run with
  the current WBGeo version has not been checked yet.

The full model has no simulation yet.

**Open:**
- Review the simulation settings.
- Run the simulation on the full model.
