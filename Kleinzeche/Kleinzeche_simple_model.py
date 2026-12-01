"""
Kleinzeche — Simple (2.5D) structural model
============================================
Simplified model using Profile A picks only, extruded along strike.
Input data loaded from pre-built CSV files in input_data/.
Run data_preparation/step3_prepare_input_data.py to regenerate those files after re-picking.

Formations (youngest → oldest):
  Strat_Series3  Gravel-1
  Strat_Series2  Loose-1
  Strat_Series1  Silt-1 / Sand-1 / Silt-2 / Sand-2 / Silt-3 / Sand-3

Fault-1 active for Strat_Series2 upward.  Gravel-1 is post-fault.

Grid (also the simulation box):
  X : 380040 – 380120   Y : 5700875 – 5700945   Z : 40 – 125 m a.s.l. (ground surface at 125 m)

Workflow: fault model -> structural model -> implicit and unstructured mesh with the wells
MP1 and MO1 and the drift between them -> GOLEM simulation of a 90-day heat storage test
(needs Docker with the GOLEM image).
"""
# Importing necessary libraries
import json
import os
import sys

import numpy as np
import pandas as pd
import pyvista as pv
from PIL import Image as PILImage

from core.object_components import InputData_StructuralElements, InputData_FaultElements
from core.structural_modeling_components.structural_objects.grids.grid_classes import RegularGrid
from core.structural_modeling_components.structural_modeling_visualization.structural_modeling_visualization import (
    plot_structural_model_2D,
    plot_structural_model_3D,
    plot_fault_model_3D,
)
from core.structural_modeling_components import general, general_faults
from core.meshing_components.explicit.unstructured.mesh_data import (
    create_unstructured_mesh_data,
    load_wells_from_csv,
)
from core.meshing_components.meshing_visualization.meshing_visualization import plot_mesh_3d
from core.meshing_components.implicit.export_implicit import create_implicit_structured_mesh
from core.meshing_components.mesh_format.mesh_export import export_mesh_results_to_exodus
from core.meshing_components.explicit.unstructured.refinement_mesh import (
    Refinement, LinearWellRefinement, FaultRefinement)
from core.simulation_components.simulation_packages.golem.golem_model_builder import GolemCustomBuilder
from core.simulation_components.simulation_packages.golem.golem_run import run_simulation_golem
from core.simulation_components.simulation_packages.simulation_export import export_simulation_results
from core.simulation_components.simulation_visualization.simulation_visualization import (
    plot_builder_materials, plot_variable_at_a_time, plot_cross_section_2D, plot_variable_time_series)


# Folder of this script, so the paths below work from any working directory.
# Run cell by cell in a console (no __file__), start the console in the
# case-studies folder or in Kleinzeche/.
try:
    _SECTION_DIR = os.path.dirname(os.path.abspath(__file__))
except NameError:
    _SECTION_DIR = next((d for d in (os.path.join(os.getcwd(), "Kleinzeche"), os.getcwd())
                         if os.path.isdir(os.path.join(d, "input_data"))), None)
    if _SECTION_DIR is None:
        raise RuntimeError("Start the console in the case-studies folder or in Kleinzeche/.")

_INPUT_DATA_DIR = os.path.join(_SECTION_DIR, "input_data")
_PREP_DIR = os.path.join(_SECTION_DIR, "data_preparation")

# The shared Kleinzeche helpers (data_preparation/kleinzeche_shared.py) are a local module, not an installed package
if _PREP_DIR not in sys.path:
    sys.path.insert(0, _PREP_DIR)

from kleinzeche_shared import (
    BOREHOLES, BH_COLORS, COLLARS, Z_MIN, Z_MIN_A,
    FORMATION_COLORS, FAULT_FORMATIONS, FAULT_COLORS, TUBE_RADIUS,
    PATH_A, CSV_PATH, MARKER_CACHE,
    find_data_bbox, georeference_section, make_section_mesh,
)

#%%

# WORKFLOW Kleinzeche Simple Model: 2.5D structural model with Fault-1, extruded along strike

#%%

# Load input data
surface_points       = pd.read_csv(os.path.join(_INPUT_DATA_DIR, 'simple_surface_points.csv'))
orientations         = pd.read_csv(os.path.join(_INPUT_DATA_DIR, 'simple_orientations.csv'))
fault_surface_points = pd.read_csv(os.path.join(_INPUT_DATA_DIR, 'fault1_surface_points.csv'))
fault_orientations   = pd.read_csv(os.path.join(_INPUT_DATA_DIR, 'fault1_orientations.csv'))

#%%

# Create a grid for the model. The extent is also the simulation box: the GOLEM input file
# (input_data/simulation/) assumes the ground surface at z = 125 m.
grid = RegularGrid(
    extent=(380040, 380120, 5700875, 5700945, Z_MIN, 125),
    resolution=(100, 100, 100),
)

#%%

# Create input data for the fault elements
data_faults = InputData_FaultElements(
    name='Kleinzeche_simple',
    fault_surface_points=fault_surface_points,
    fault_orientations=fault_orientations,
    fault_names=['Fault-1'],
)

#%%

# Create FaultFrame
fault_frame = general_faults.build_fault_frame(
    input_data_fault_elements=data_faults,
    grid=grid,
)
fault_frame.detailed_report()

#%%

# Plot fault model input data
plot_fault_model_3D(fault_frame)

#%%

# Compute fault domains
fault_model_result = general_faults.compute_fault_domains(fault_frame)

#%%

# Plot fault domain results
plot_fault_model_3D(fault_model_result.fault_frame)

#%%

# Create input data for structural elements
_available = set(surface_points['formation'].unique())
_ALL_SERIES = [
    ('Strat_Series3', ('Gravel-1',)),
    ('Strat_Series2', ('Loose-1',)),
    ('Strat_Series1', ('Silt-1', 'Sand-1', 'Silt-2', 'Sand-2', 'Silt-3', 'Sand-3')),
]
mapping_object = {}
for _series, _fms in _ALL_SERIES:
    _present = tuple(f for f in _fms if f in _available)
    if _present:
        mapping_object[_series] = _present

data_elements = InputData_StructuralElements(
    name='Kleinzeche_simple',
    mapping_object=mapping_object,
    surface_points=surface_points,
    orientations=orientations,
)

#%%

# Create StructuralFrame and configure colors, fault activity, and interpolation
frame = general.build_structural_frame(
    input_data_elements=data_elements,
    grid=grid,
    fault_model_results=fault_model_result,
)

for _series, _fms in _ALL_SERIES:
    if _series not in mapping_object:
        continue
    for _fm in mapping_object[_series]:
        if _fm in FORMATION_COLORS:
            frame[_series][_fm].set_color(FORMATION_COLORS[_fm])

frame.set_fault_activity_by_group(fault_name='Fault-1', group_name='Strat_Series2')

for _series in mapping_object:
    frame[_series].set_interpolation_method('Universal Co-Kriging')

frame.detailed_report()

#%%

# Plot input data (2D and 3D possible)
plot_structural_model_3D(frame)

#%%

# Compute structural model
structural_model_result = general.compute_structural_model(
    frame,
    extract_meshes=True,
    verbose=True,
)

#%%

# Plot the results (2D and 3D possible)
plot_structural_model_2D(structural_model_result.structural_frame)
plot_structural_model_3D(
    structural_model_result.structural_frame,
    show_surface_meshes=True,
    show_orientations=True,
)

#%%

# Combined 3D visualization with Profile A section and borehole trajectories
_csv = pd.read_csv(CSV_PATH)

with open(MARKER_CACHE) as _f:
    _markers = {k: tuple(v) for k, v in json.load(_f).items()}

_bbox_A    = find_data_bbox(PATH_A)
_corners_A = georeference_section(
    BOREHOLES['MP1'], BOREHOLES['MO1'],
    _markers['MP1'], _markers['MO1'],
    _bbox_A, Z_MIN_A,
)
_tex_A = pv.read_texture(PATH_A)

p = plot_structural_model_3D(
    structural_model_result.structural_frame,
    show_surface_meshes=True,
    show_orientations=False,
    show=False,
)

_section_actors = [
    p.add_mesh(
        make_section_mesh(_corners_A, _bbox_A, PILImage.open(PATH_A).size),
        texture=_tex_A, opacity=0.9,
    ),
]

_borehole_actors = []

for _name, _bh in BOREHOLES.items():
    _borehole_actors.append(
        p.add_mesh(pv.Sphere(radius=TUBE_RADIUS, center=(_bh[0], _bh[1], _bh[2])),
                   color=BH_COLORS[_name])
    )
    _borehole_actors.append(
        p.add_point_labels(
            np.array([[_bh[0], _bh[1], _bh[2]]]), [_name],
            font_size=14, bold=True, text_color=BH_COLORS[_name],
            always_visible=True, shape_opacity=0.0,
        )
    )

_df_fault = _csv[_csv['formation'].isin(FAULT_FORMATIONS)].copy()
_df_bh    = _csv[~_csv['formation'].isin(FAULT_FORMATIONS)].copy()
_df_bh['_key'] = _df_bh.apply(lambda r: (round(r['X'], 1), round(r['Y'], 1)), axis=1)

for _key, _grp in _df_bh.groupby('_key'):
    _grp   = _grp.sort_values('Z', ascending=False).reset_index(drop=True)
    _x, _y = float(_grp.iloc[0]['X']), float(_grp.iloc[0]['Y'])
    _z_top = COLLARS.get(_key, float(_grp['Z'].max()))
    for _, _row in _grp.iterrows():
        _z_bot = float(_row['Z'])
        _color = FORMATION_COLORS.get(_row['formation'], '#888888')
        if _z_top > _z_bot:
            _borehole_actors.append(
                p.add_mesh(
                    pv.Line((_x, _y, _z_top), (_x, _y, _z_bot)).tube(radius=TUBE_RADIUS),
                    color=_color,
                )
            )
        _z_top = _z_bot

for _fn, _fg in _df_fault.groupby('formation'):
    _pts = np.column_stack([_fg['X'].values, _fg['Y'].values, _fg['Z'].values])
    _borehole_actors.append(
        p.add_mesh(pv.PolyData(_pts), color=FAULT_COLORS.get(_fn, 'black'),
                   point_size=8, render_points_as_spheres=True)
    )

def _toggle_section(flag):
    for _a in _section_actors:
        _a.SetVisibility(flag)

def _toggle_boreholes(flag):
    for _a in _borehole_actors:
        _a.SetVisibility(flag)

p.add_checkbox_button_widget(
    _toggle_section, value=True, position=(10, 10), size=30,
    border_size=3, color_on='white', color_off='grey', background_color='grey',
)
p.add_text('Section A',  position=(0.065, 0.012), font_size=11, color='white', shadow=True)

p.add_checkbox_button_widget(
    _toggle_boreholes, value=True, position=(10, 50), size=30,
    border_size=3, color_on='white', color_off='grey', background_color='grey',
)
p.add_text('Boreholes', position=(0.065, 0.062), font_size=11, color='white', shadow=True)

p.show()

#%%

# Compute 3D meshes based on the structural model result

# Implicit structured mesh (without engineering objects)
mesh_implicit = create_implicit_structured_mesh(geomodel_result=structural_model_result)

# Load engineering objects and compute explicit unstructured mesh:
# wells MP1 and MO1 (drift level z 63 m up to 69 / 76 m) and the drift between them
wells = load_wells_from_csv(os.path.join(_INPUT_DATA_DIR, 'engineering_objects/kleinzeche_wells.csv'))

# Finer mesh around the wells (0.75 m at the wells, 3 m from 35 m distance on)
refinement = Refinement()
refinement.wells = LinearWellRefinement(SizeMin=0.75, SizeMax=3.0, DistMin=5.0, DistMax=35.0)

# Optional: also refine around the fault (makes meshing slower)
# refinement.faults = FaultRefinement(SizeMin=0.8, SizeMax=3.0, DistMin=5.0, DistMax=35.0)

mesh_explicit_unstructured = create_unstructured_mesh_data(
    geomodel_result=structural_model_result,
    wells=wells,
    mesh_size=3,
    curve_mesh_size=2,
    refinement=refinement,
)

#%%

# Plot the meshing results
plot_mesh_3d(mesh_explicit_unstructured, structural_model_result, show_plotter=True)
plot_mesh_3d(mesh_implicit, structural_model_result, show_plotter=True)

#%%

# Optional: Example of how to export the unstructured mesh to Exodus format.
# Similar functions are available for other formats (VTU, VTK, FEFLOW, GMSH, STL, VTM, Ansys, Abaqus).
# buf = export_mesh_results_to_exodus(mesh_explicit_unstructured, type='unstr')
# with open("filename_kleinzeche_simple.exo", "wb") as f:
#     f.write(buf.getvalue())

#%%

# Simulation with GOLEM: seasonal heat storage test (requires Docker with the GOLEM image)
#
# Water is pumped from MP1 into MO1 (rate 3, both at z = 69 m) for 90 days while the
# injection point is held at 40 °C; the run then continues until 2 years to show the
# recovery. The physics is a hand-written GOLEM input file (custom problem); the rock
# properties per mesh block and the injection schedule are documented in its header.
# A full run takes several hours on 4 cores and writes a few GB of results.
_SIM_DIR = os.path.join(_INPUT_DATA_DIR, 'simulation')
with open(os.path.join(_SIM_DIR, 'kleinzeche_simple_heat_storage.i'), encoding='utf-8') as _f:
    golem_input = _f.read()

golem_problem = GolemCustomBuilder(
    input_file_contents=golem_input,
    mesh_results=mesh_explicit_unstructured,
    geomodel_result=structural_model_result,
    # staged as files/ next to the input file (the injection schedule)
    auxiliary_files_dir=os.path.join(_SIM_DIR, 'auxiliary'),
)

# Check the material assignment before running the solver
plot_builder_materials(golem_problem)
plot_builder_materials(golem_problem, property_name='permeability_initial')

#%%

# Run the simulation. GOLEM runs in a Docker container started from the image below.
golem_image = "registry.git.rwth-aachen.de/wbgeo/container-registry/golem:latest"
golem_results = run_simulation_golem(
    problem=golem_problem,
    image_name=golem_image,
    workspace_dir=os.environ.get("GOLEM_PROJECT_DIR", "./projects"),
    nproc=4,
    stream_output=True,
)

#%%

# Plot the simulation results: temperature at the end of the 90-day charging phase and
# at the end of the run, a vertical section through both wells, and the temperature at
# the top of MO1 over time
_MO1 = (380091.6, 5700920.9, 69.0)
_times = sorted(golem_results.nodes_by_time.keys())
_day90 = min(_times, key=lambda t: abs(t - 90 * 86400))
plot_variable_at_a_time(golem_results, "T", time=_day90, cmap="coolwarm")
plot_variable_at_a_time(golem_results, "T", time=_times[-1], cmap="coolwarm")
# vertical section through MP1 and MO1, day 90 next to the end of the run
plot_cross_section_2D(golem_results, "T", time_a=_day90, time_b=_times[-1],
                      origin=_MO1, normal=(-0.538, 0.843, 0.0), cmap="coolwarm")
plot_variable_time_series(golem_results, "T", point=_MO1)

#%%

# Optional: Export the results (Exodus file, plus input files and solver output)
# buf = export_simulation_results(golem_results, format="exodus")
# with open("kleinzeche_simple_golem_results.zip", "wb") as f:
#     f.write(buf.getvalue())
