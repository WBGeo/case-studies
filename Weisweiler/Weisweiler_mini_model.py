"""
Weisweiler — Mini structural model (outdated, work in progress)
================================================================
Small demonstration model of the Carboniferous and Devonian units at Weisweiler
from a handful of surface points and orientations. This model is outdated: an updated
Weisweiler model based on new data is in preparation and will replace it (see
README.md).

Formations (youngest → oldest), all in one group without faults:
  Strat_Series1  BreitgangFM / KrebsTraufeFM / WilhelmineFM /
                 ObererKohlenkalkGP / MittlererKohlenkalkGP / CondrozGP

Grid: X 5623500 – 5640000, Y 32304500 – 32305500, Z -3000 – 500 m.
The input coordinates are not properly georeferenced: X holds the northing and Y the
UTM 32N easting with the zone number in front (see README.md).

Workflow: structural model -> implicit mesh (the unstructured mesh currently fails, see
README.md). No faults, wells or simulation.
"""
# Importing necessary libraries
from pathlib import Path

import pandas as pd

from core.object_components import InputData_StructuralElements
from core.structural_modeling_components.structural_objects.grids.grid_classes import RegularGrid
from core.structural_modeling_components.structural_modeling_visualization.structural_modeling_visualization import (
    plot_structural_model_2D, plot_structural_model_3D)
from core.structural_modeling_components import general
from core.meshing_components.explicit.unstructured.mesh_data import create_unstructured_mesh_data
from core.meshing_components.meshing_visualization.meshing_visualization import plot_mesh_3d
from core.meshing_components.implicit.export_implicit import create_implicit_structured_mesh
from core.meshing_components.mesh_format.mesh_export import export_mesh_results_to_exodus

# Folder of this script, so the paths below work from any working directory.
# Run cell by cell in a console (no __file__), start the console in the
# case-studies folder or in Weisweiler/.
try:
    _SECTION_DIR = Path(__file__).resolve().parent
except NameError:
    _SECTION_DIR = next((p for p in (Path.cwd() / "Weisweiler", Path.cwd()) if (p / "input_data").is_dir()), None)
    if _SECTION_DIR is None:
        raise RuntimeError("Start the console in the case-studies folder or in Weisweiler/.")

_INPUT_DATA_DIR = _SECTION_DIR / "input_data"

#%%

# WORKFLOW Weisweiler Mini Model: one stratigraphic group, no faults

#%%

# Load input data
surface_points = pd.read_csv(_INPUT_DATA_DIR / "mini_surface_points.csv")
orientations = pd.read_csv(_INPUT_DATA_DIR / "mini_orientations.csv")

#%%

# Create a grid for the model
grid = RegularGrid(
    extent=(5623500, 5640000, 32304500, 32305500, -3000, 500),
    resolution=(250, 20, 125),
)

#%%

# Create input data for the structural elements
data_elements = InputData_StructuralElements(
    name='Weisweiler_mini',
    mapping_object={
        "Strat_Series1": ('BreitgangFM', 'KrebsTraufeFM', 'WilhelmineFM',
                          'ObererKohlenkalkGP', 'MittlererKohlenkalkGP', 'CondrozGP'),
    },
    surface_points=surface_points,
    orientations=orientations,
)

#%%

# Create a StructuralFrame
frame = general.build_structural_frame(input_data_elements=data_elements, grid=grid)
frame.detailed_report()

# Plot the input data (2D and 3D possible)
plot_structural_model_2D(frame)
plot_structural_model_3D(frame)

#%%

# Interpolation method of the group
frame["Strat_Series1"].set_interpolation_method("Universal Co-Kriging")

# Configure interpolation parameters if needed (available parameters depend on the interpolation method)
# frame["Strat_Series1"].configure_interpolation_params()
# frame.detailed_report()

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
plot_structural_model_3D(structural_model_result.structural_frame, show_surface_meshes=True)

# Optional: Plotting age masks and scalar fields
# structural_model_result.structural_frame.plot_scalar_field_section(group_nr=0, axis='y', index=10)
# structural_model_result.structural_frame.plot_age_mask_section(group_nr=0, axis='y', index=10)

#%%

# Compute 3D meshes based on the structural model result

# Implicit structured mesh
mesh_implicit = create_implicit_structured_mesh(geomodel_result=structural_model_result)

# Explicit unstructured mesh: currently fails for this model in GMSH ("PLC Error: A segment
# and a facet intersect"), so it is commented out (see README.md). The structured explicit
# mesh is not available either: it needs layers that extend across the whole model.
# mesh_explicit_unstructured = create_unstructured_mesh_data(
#     geomodel_result=structural_model_result,
#     mesh_size=50,
#     curve_mesh_size=8,
#     mapping_litho='none',
# )

#%%

# Plot the meshing results
plot_mesh_3d(mesh_implicit, structural_model_result, show_plotter=True)
# plot_mesh_3d(mesh_explicit_unstructured, structural_model_result, show_plotter=True)

#%%

# Optional: Example of how to export the implicit mesh to Exodus format.
# Similar functions are available for other formats (VTU, VTK, FEFLOW, GMSH, STL, VTM, Ansys, Abaqus).
# buf = export_mesh_results_to_exodus(mesh_implicit, type='imp')
# with open("weisweiler_mini.exo", "wb") as f:
#     f.write(buf.getvalue())
