# WBGeo case studies

Real-world example workflows for [WBGeo](https://github.com/WBGeo/codebase), the open-source workbench for structural geological modeling, mesh generation and process simulation. The synthetic example models stay in the main repository; this repository holds the larger case studies with their input data.

| Case study | Contents |
|---|---|
| [`Groß_Schoenebeck`](Groß_Schoenebeck) | Geothermal research site (North German Basin): structural model, unstructured mesh with wells, GOLEM simulation input files |
| [`Kleinzeche`](Kleinzeche) | Simple and full structural model with meshing |
| [`Weisweiler`](Weisweiler) | Small demonstration model ("Mini") |

## Running the scripts

The scripts use WBGeo as a library (`from core....` imports). Until WBGeo is released on PyPI, run them with a checkout of the [main repository](https://github.com/WBGeo/codebase) set up as described in its README, with that checkout on `PYTHONPATH`. Some scripts still build paths relative to the main repository; this is tracked in the issues of this repository.

The documentation of all components is at https://wbgeo.github.io/.

## Licence

European Union Public Licence v1.2, as for WBGeo (see [LICENSE](LICENSE)).
