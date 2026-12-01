# Kleinzeche simple model: seasonal heat storage test, GOLEM (thermo-hydraulic)
#
# Water is pumped at a rate of 3 from well MP1 (extraction) into well MO1 (injection),
# both at z = 69 m, for 90 days, while the injection point is held at 40 C; then the
# model runs on until 2 years to show the recovery. All six model faces keep the initial
# hydrostatic pressure and the geothermal gradient (Dirichlet).
#
# Mesh blocks (from Kleinzeche_simple_model.py, unstructured mesh with wells):
#   1-9 rock units (lyr00 = oldest ... lyr08 = youngest), 10-11 Fault-1, 12-13 wells
#   MP1/MO1, 14 drift between the wells at z = 63 m. The block numbers follow the
#   mesh: check them with plot_builder_materials before a run if the model changes.
# The injection schedule (files/injection_active_90d_2y_dtg010.csv) is staged from
# input_data/simulation/auxiliary/.
#
# Changes against the original setup used for the 2026 presentation:
#   - extraction point at y = 5700894.9 (on the MP1 well; was 5700894.0, 0.9 m off)
#   - schedule: the 40 C condition ends at day 90 together with the pumping (it stayed
#     on for one more time step before)
#   - permeability_aux: index = 0 given explicitly (required by the GOLEM image of 2026-11-13)

[Mesh]
  [input_mesh]
    type = FileMeshGenerator
    file = ${GOLEM_MESH_FILE}
  []
  [rename_block]
    type = RenameBlockGenerator
    input = input_mesh
    old_block = '1 2 3 4 5 6 7 8 9 10 11 12 13 14'
    new_block = 'lyr00 lyr01 lyr02 lyr03 lyr04 lyr05 lyr06 lyr07 lyr08 frac0 frac1 wellMP wellMO shaft1'
  []
  [rename_boundary]
    type = RenameBoundaryGenerator
    input = rename_block
    old_boundary = '1 2 3 4 5 6'
    new_boundary = 'left right front back bottom top'
  []
  [source]
    type = ExtraNodesetGenerator
    input = rename_boundary 
    coord = '380091.6 5700920.9 69' # drift at 63, top of well MO1 at 76
    new_boundary = 'source'
    use_closest_node = true
    # tolerance = 1.0e-1
  []
[]
[Functions]
   [geotherm_func]
      # Define geothermal gradient function
      # NB: -ve because z points upwards and T increases downwards
      # T(z)=T_top - dT_geo*z
      type = ParsedFunction
      expression = '9.0 - 0.03 * (z - 125)'  # Tsurf=9, dT_geo=0.03K/m
      # Values picked so that T~11.0 at drift depth, as measured (SS input) 
   []
   [hydrohead_func]
      # For using hydraulic head in the pore pressure IC
      type = ParsedFunction
      expression = '1.0e5 + (0 - (z-125)) * 9.81 * 1000'
      # *1000 for the constant fluid density
      # *9.81 for the constant gravity
      # (z-125) to account for surface at z=125
      # +1.0e5 for pressure at the surface
      # 0 for the hydralic head (here, the deviation from hydrostatic)
      #           if hh>0, p is larger  than hydrostatic
      #           if hh<0, p is smaller than hydrostatic
   []
   [inj_active]
      type = GolemFunctionReadFile
      file = 'files/injection_active_90d_2y_dtg010.csv' # injection_active.csv
   []
[]
[Variables]
  [pore_pressure]
    order = FIRST
    family = LAGRANGE
    [InitialCondition]
      type = FunctionIC             
      function = hydrohead_func   
    []
    
  []
  [temperature]
    [InitialCondition]
      # Geothermal Gradient
      type = FunctionIC
      function = geotherm_func
    []
  []
[]

[GlobalParams]
  pore_pressure = pore_pressure
  temperature = temperature
  gravity_acceleration = 9.81
  fluid_density_initial = 1.0e3
  fluid_density_uo = fluid_density_constant
  fluid_viscosity_initial = 1.0e-3
  fluid_viscosity_uo = fluid_viscosity_constant 
  fluid_heat_capacity_uo = fluid_heat_capacity_constant
  fluid_thermal_conductivity_uo = fluid_thermal_conductivity_constant
  scaling_uo = scaling
  supg_uo = supg
[]

[Kernels] 
  [Darcy]
    type = GolemKernelH
    variable = pore_pressure
  []
  [H_storage]
    type = GolemKernelTimeH
    variable = pore_pressure
  []
  [T_storage]
    type = GolemKernelTimeTSUPG
    variable = temperature
  []
  [Fourier_diffusion]
    type = GolemKernelT
    variable = temperature
  []
  [T_advection]
    type = GolemKernelTHSUPG
    variable = temperature
  []
[]

[BCs]
  [pressure_bc]
     type = FunctionDirichletBC
     variable = pore_pressure
     boundary = 'front back right left top bottom' 
     function = hydrohead_func
  []
  [temperature_bc]
    type = FunctionDirichletBC
    variable = temperature
    boundary = 'front back right left top bottom'
    function = geotherm_func
  []
  [injection_temperature]
    type = DirichletBC
    variable = temperature
    boundary = 'source'
    value = 40. 

    # # If T_inj is varying through time, read it from file
    # type = GolemFunctionReadFile
    # file = './BCs/source_temperature.csv'
    # execute_on = 'INITIAL' 
  []
[]

[Controls]
  [injection_active]
    type = GolemTimeControl
    enable_objects = 'BCs::injection_temperature'
    function = inj_active
  []
[]

[Materials]
  [clay]
    type = GolemMaterialTHSUPG
    block = 'lyr00'
    porosity_initial = 0.03
    porosity_uo = porosity_constant
    fluid_modulus = 2.5e9
    permeability_type = isotropic
    permeability_initial = 1e-13
    permeability_uo = permeability_constant
    solid_density_uo = solid_density_domain
    solid_thermal_conductivity_uo = lambda_domain
    solid_heat_capacity_uo = cp_domain
  []
  [sand]
    type = GolemMaterialTHSUPG
    block = 'lyr01 lyr03 lyr05'
    porosity_initial = 0.03
    porosity_uo = porosity_constant
    fluid_modulus = 2.5e9
    permeability_type = isotropic
    permeability_initial = 1e-12
    permeability_uo = permeability_constant
    solid_density_uo = solid_density_domain
    solid_thermal_conductivity_uo = lambda_domain
    solid_heat_capacity_uo = cp_domain
  []
  [silt]
    type = GolemMaterialTHSUPG
    block = 'lyr02 lyr04 lyr06'
    porosity_initial = 0.03
    porosity_uo = porosity_constant
    fluid_modulus = 2.5e9
    permeability_type = isotropic
    permeability_initial = 5e-13
    permeability_uo = permeability_constant
    solid_density_uo = solid_density_domain
    solid_thermal_conductivity_uo = lambda_domain
    solid_heat_capacity_uo = cp_domain
  []
  [surf]
    type = GolemMaterialTHSUPG
    block = 'lyr07 lyr08'
    porosity_initial = 0.03
    porosity_uo = porosity_constant
    fluid_modulus = 2.5e9
    permeability_type = isotropic
    permeability_initial = 1e-11
    permeability_uo = permeability_constant
    solid_density_uo = solid_density_domain
    solid_thermal_conductivity_uo = lambda_domain
    solid_heat_capacity_uo = cp_domain
  []
  [fracs]
    type = GolemMaterialTHSUPG
    block = 'frac0 frac1'
    material_type = FRAC
    fracture_aperture_uo = a_constant
    porosity_initial = 1
    porosity_uo = porosity_constant
    fluid_modulus = 2.5e9
    permeability_initial = 8.33333e-10 # overwritten
    permeability_uo = permeability_cubic_law
  []
  [well] 
    type = GolemMaterialTHSUPG
    block = 'wellMO wellMP'
    material_type = well
    scaling_factor_initial = 0.0833  
    porosity_initial = 1
    porosity_uo = porosity_constant
    permeability_initial = 1.0e-8 # 1e5-times larger than for hostrock
    permeability_uo = permeability_constant
    fluid_modulus = 2.5e9
  []
  [shaft]
    type = GolemMaterialTHSUPG
    block = 'shaft1'
    material_type = well 
    scaling_factor_initial = 0.0833
    # SS: drift has a >known< porosity of 45% only, likely because of partial filling
    # Not sure whether it makes sense, to use 0.45 as initial porosity value here.
    porosity_initial = 1 
    porosity_uo = porosity_constant
    permeability_initial = 1.0e-8 # 1.0e-6  
    permeability_uo = permeability_constant
    fluid_modulus = 2.5e9
  []
[]  

[AuxVariables]
  [v_x]
    order = CONSTANT
    family = MONOMIAL
  []
  [v_y]
    order = CONSTANT
    family = MONOMIAL
  []
  [v_z]
    order = CONSTANT
    family = MONOMIAL
  []
  [vd_x]
    order = CONSTANT
    family = MONOMIAL
  []
  [vd_y]
    order = CONSTANT
    family = MONOMIAL
  []
  [vd_z]
    order = CONSTANT
    family = MONOMIAL
  []
  [frac_aperture]
    order = CONSTANT
    family = MONOMIAL
    block = 'frac0 frac1'
  []
  [porosity]
    order = CONSTANT
    family = MONOMIAL
  []
  [permeability]
    order = CONSTANT
    family = MONOMIAL
  []
[]

[DiracKernels]
  [out] # This is MP1
    type = GolemDiracKernelTH
    variable = pore_pressure
    source_point = '380050.9 5700894.9 69'
    source_type = extraction 
    constant_rate = 3
    start_time = 0.0
    end_time = 7776000    # 90 days
  []
  [inj] # This is MO1
    type = GolemDiracKernelTH
    variable = pore_pressure
    source_point = '380091.6 5700920.9 69'
    source_type = injection
    constant_rate = 3
    start_time = 0.0
    end_time = 7776000    # 90 days
  []
[]

[AuxKernels]
  [v_x_aux]
    type = GolemFluidVelocity
    variable = v_x
    component = 0
    execute_on = 'TIMESTEP_END'
  []
  [v_y_aux]
    type = GolemFluidVelocity
    variable = v_y
    component = 1
    execute_on = 'TIMESTEP_END'
  []
  [v_z_aux]
    type = GolemFluidVelocity
    variable = v_z
    component = 2
    execute_on = 'TIMESTEP_END'
  []
  [vd_x_aux]
    type = GolemDarcyVelocity
    variable = vd_x
    component = 0
    execute_on = 'TIMESTEP_END'
  []
  [vd_y_aux]
    type = GolemDarcyVelocity
    variable = vd_y
    component = 1
    execute_on = 'TIMESTEP_END'
  []
  [vd_z_aux]
    type = GolemDarcyVelocity
    variable = vd_z
    component = 2
    execute_on = 'TIMESTEP_END'
  []
 # [frac_permeability_aux]
 #   type = MaterialStdVectorAux
 #   variable = frac_permeability
 #   property = permeability
 #   index = 0
 #   execute_on = 'TIMESTEP_END'
 # []
  [frac_aperture_aux]
   type = MaterialRealAux
   variable = frac_aperture
   property = scaling_factor
   block = 'frac0 frac1'
   execute_on = 'INITIAL TIMESTEP_END'
  []
  [porosity_aux]
    type = MaterialRealAux
    variable = porosity
    property = porosity
  []
  [permeability_aux]
    type = MaterialStdVectorAux
    variable = permeability
    property = permeability
    index = 0  # isotropic permeability: first entry (required by newer MOOSE versions)
  []
[]

[UserObjects]
  [scaling]
    type = GolemScaling
    characteristic_stress = 1
    characteristic_length = 1
    characteristic_time = 1
    characteristic_temperature = 1
    execute_on = 'INITIAL'
  []
  [supg]
    type = GolemSUPG
    execute_on = 'INITIAL'
  []
  [fluid_density_constant]
    type = GolemFluidDensityConstant
    execute_on = 'INITIAL'
  []
  [fluid_viscosity_constant]
    type = GolemFluidViscosityConstant
    execute_on = 'INITIAL'
  []
  [porosity_constant]
    type = GolemPorosityConstant
    execute_on = 'INITIAL'
  []
  [permeability_constant]
    type = GolemPermeabilityConstant
    execute_on = 'INITIAL'
  []
  [permeability_cubic_law]
    type = GolemPermeabilityCubicLaw
    execute_on = 'INITIAL'
  []
  [solid_density_domain]
    type = GolemSolidDensityConstant
    value = 2.6e3
    execute_on = 'INITIAL'
  []
  [lambda_domain]
    type = GolemSolidThermalConductivityConstant
    value = 2. # 3
    execute_on = 'INITIAL'
  []
  [cp_domain]
    type = GolemSolidHeatCapacityConstant
    value = 500. # 950
    execute_on = 'INITIAL'
  []
  [a_constant]
    type = GolemFractureApertureConstant
    value = 1e-4
    execute_on = 'INITIAL'
  []
  [fluid_heat_capacity_constant]
    type = GolemFluidHeatCapacityConstant
    value = 4.2e3
    execute_on = 'INITIAL'
  []
  [fluid_thermal_conductivity_constant]
    type = GolemFluidThermalConductivityConstant
    value = 0.65
    execute_on = 'INITIAL'
  []
[]
[VectorPostprocessors]
  [T_drift]
    type = LineValueSampler
    variable = temperature
    start_point = '380050.9 5700894.9 63'
    end_point   = '380091.6 5700920.9 63'
    sort_by = x
    num_points = 50
    execute_on = 'INITIAL TIMESTEP_END' 
  []
[]
[Postprocessors]
  [pp_out]
    type = PointValue
    point = '380050.9 5700894.9 69'
    variable = pore_pressure
    execute_on = 'INITIAL TIMESTEP_END'
    outputs = csv
  []
  [T_out]
    type = PointValue
    point = '380050.9 5700894.9 69'
    variable = temperature
    execute_on = 'TIMESTEP_END'
    outputs = csv
  []
  [pp_inj]
    type = PointValue
    point = '380091.6 5700920.9 69'
    variable = pore_pressure
    execute_on = 'TIMESTEP_END'
    outputs = csv
  []
  [T_inj]
    type = PointValue
    point = '380091.6 5700920.9 69'
    variable = temperature
    execute_on = 'TIMESTEP_END'
    outputs = csv
  []
  [T_top_MO1]
    type = PointValue
    point = '380091.6 5700920.9 76'
    variable = temperature
    execute_on = 'TIMESTEP_END'
    outputs = csv
  []
  [T_bot_MO1]
    type = PointValue
    point = '380091.6 5700920.9 63'
    variable = temperature
    execute_on = 'TIMESTEP_END'
    outputs = csv
  []
  [T_bot_MP1]
    type = PointValue
    point = '380050.9 5700894.9 63'
    variable = temperature
    execute_on = 'TIMESTEP_END'
    outputs = csv
  []
  [a_frac]
    type = ElementAverageValue
    variable = frac_aperture
    block = 'frac0 frac1'
    execute_on = 'INITIAL TIMESTEP_END'
    outputs = csv
  []
[]

[Preconditioning]
  [FSP]
    type = FSP
    full = true
    topsplit = 'HT'
    [HT]
      splitting = 'H T'
      splitting_type = additive
      petsc_options_iname = '-ksp_type
                             -ksp_rtol -ksp_max_it
                             -snes_type -snes_linesearch_type
                             -snes_atol -snes_rtol -snes_stol -snes_max_it'
      petsc_options_value = 'fgmres
                             1e-8 100
                             newtonls basic
                             1e-8 1e-4 0 200' # '1e-10 1e-4 0 1000'
    []
    [H]
      vars = 'pore_pressure'
      petsc_options_iname = '-ksp_type
                             -pc_type -pc_hypre_type'
      petsc_options_value = 'preonly
                             hypre boomeramg'
    []
    [T]
      vars = 'temperature'
      petsc_options_iname = '-ksp_type
                             -pc_type -sub_pc_type -sub_pc_factor_levels
                             -ksp_rtol -ksp_max_it'
      petsc_options_value = 'fgmres
                             asm ilu 1
                             1e-4 500'
    []
  []
[]

[Executioner]
  type = Transient
  solve_type = NEWTON
  start_time = 0.0
  end_time = 64164161 # 2 yrs in sec
  # dt = 86400
  automatic_scaling = true
  compute_scaling_once = false
  [TimeStepper]
    type = TimeSequenceStepper
    time_sequence ='0 1 3600 7200 10800 21600 32400 43200 54000 64800 75600 86400 172800 259200 345600 432000 518400 604800 691200 777600 864000 950400 1036800 1123200 1209600 1296000 1382400 1468800 1555200 1641600 1728000 1814400 1900800 1987200 2073600 2160000 2246400 2332800 2419200 2505600 2592000 2678400 2764800 2851200 2937600 3024000 3110400 3196800 3283200 3369600 3456000 3542400 3628800 3715200 3801600 3888000 3974400 4060800 4147200 4233600 4320000 4406400 4492800 4579200 4665600 4752000 4838400 4924800 5011200 5097600 5184000 5270400 5356800 5443200 5529600 5616000 5702400 5788800 5875200 5961600 6048000 6134400 6220800 6307200 6393600 6480000 6566400 6652800 6739200 6825600 6912000 6998400 7084800 7171200 7257600 7344000 7430400 7516800 7603200 7689600 7776000 7862400 7957440 8061984 8176982 8303480 8442628 8595691 8764060 8949266 9152993 9377092 9623602 9894762 10193038 10521142 10882056 11279062 11715768 12196145 12724559 13305815 13945197 14648517 15422169 16273185 17209304 18239034 19371738 20617712 21988283 23495911 25154303 26978533 28985186 31192505 33620555 36291411 39229352 42461088 46015996 49926396 54227836 58959419 64164161' 
  []
[]

[Outputs]
  file_base='./output/kleinzeche'
  print_linear_residuals = false
  perf_graph = true
  print_nonlinear_converged_reason = true
  [exo]
    type = Exodus
    execute_on = 'INITIAL TIMESTEP_END'
    # interval = 7
  []
  [csv]
    type = CSV
    execute_on = 'INITIAL TIMESTEP_END'
    # interval = 1
  []
[]
