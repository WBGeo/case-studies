# Kleinzeche

Small shallow site model built from two geological cross-sections (Profile A and
Profile B) and borehole data: a stratigraphic model with one fault (Fault-1),
followed by meshing and, for the simple model, a GOLEM simulation of a heat storage
test. Coordinates are UTM zone 32N (WGS84), elevations in metres
above sea level.

There are two models:

| Script | Model |
|---|---|
| `Kleinzeche_simple_model.py` | 2.5D model from Profile A only, extruded along strike; implicit and unstructured mesh with the wells; GOLEM simulation of a 90-day heat storage test |
| `Kleinzeche_full_model.py` | Full model from Profiles A and B, incl. the Clay/Coal units below; unstructured mesh (very long runtime, see below); no simulation yet |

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

```
Kleinzeche/
  Kleinzeche_simple_model.py      model scripts: run these
  Kleinzeche_full_model.py
  input_data/                     model input (written by step 3 below)
    simple_*.csv, full_*.csv        surface points and orientations of the two models
    fault1_*.csv                    Fault-1 (shared by both models)
    engineering_objects/            well trajectories for meshing (MP1, MO1, drift)
    simulation/                     GOLEM input of the simple model
      kleinzeche_simple_heat_storage.i      physics, materials per mesh block, output
      auxiliary/                            injection schedule (staged as files/ for GOLEM)
  data_preparation/               how input_data/ was made from the sections
    step1_georeference_sections.py
    step2_pick_section_contacts.py
    step3_prepare_input_data.py
    kleinzeche_shared.py            shared paths, borehole coordinates, colours, georeferencing
    source_data/                    original data
      Kleinzeche_profile_A.png, Kleinzeche_profile_B.png   cross-section images
      borehole_formation_tops.csv                          formation tops in the boreholes
      satellite.png, satellite_extent.json                 satellite image for the overview plot
    picks/                          hand-made picks on the section images
      marker_pixels.json              pixel positions of the boreholes on the sections
      section_picks.json              picked formation contacts
```

## Simulation (simple model)

The last part of `Kleinzeche_simple_model.py` simulates a seasonal heat storage test
with GOLEM (thermo-hydraulic): water is pumped from well MP1 into well MO1 (rate 3,
both at z = 69 m) for 90 days while the injection point is held at 40 °C, and the
model runs on until 2 years to show the recovery. The model box is the structural
model grid (ground surface at z = 125 m); the boundaries keep the hydrostatic pressure
and the geothermal gradient.

- The physics is a hand-written GOLEM input file (`input_data/simulation/`), run as a
  custom problem on the WBGeo mesh. It refers to the mesh blocks by number (1–9 rock
  units from the bottom up, 10–11 Fault-1, 12–14 wells and drift). If you change the
  model or the wells, check the assignment with `plot_builder_materials` before running.
- Needs Docker with the GOLEM image. A full run takes a few hours on 4 cores and
  writes several GB of results.

## Data preparation (only to change the input data)

The model input was derived from the section images in three steps. The results of
every step are stored in this repository, so the steps only need to be repeated to
change the picks.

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

## Known issues

- **Full model, surface point shift before meshing:** the script lowers the
  Strat_Series1 surface points on the hanging-wall side of Fault-1 by 20.5 m
  (`_SHIFT_Z`) before building the structural model. Without the shift, meshing
  fails with a GMSH error, because those surfaces end up aligned with a grid
  boundary. This changes the geology and should be replaced by a fix in the mesher.
- **Full model, meshing runtime:** with `mesh_size=1` the unstructured mesh takes
  very long, too long for a regular run. Increase `mesh_size` for a quick run.
- **Full model, no simulation:** the full model ends with the mesh; no simulation
  has been set up for it yet.
