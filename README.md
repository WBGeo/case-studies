# WBGeo case studies

Real-world example workflows for [WBGeo](https://github.com/WBGeo/codebase), the open-source workbench for structural geological modeling, mesh generation and process simulation. The synthetic example models stay in the main repository; this repository holds the larger case studies with their input data.

| Case study | Contents |
|---|---|
| [`Groß_Schoenebeck`](Groß_Schoenebeck) | Geothermal research site (North German Basin): structural model, unstructured mesh with wells, GOLEM simulation input files |
| [`Kleinzeche`](Kleinzeche) | Simple and full structural model with meshing; GOLEM heat storage simulation on the simple model |
| [`Weisweiler`](Weisweiler) | Outdated small demonstration model with an implicit mesh; work in progress, an updated model is in preparation |

## Setup

The scripts use WBGeo as a library (`from core....` imports), so WBGeo has to be installed in the Python environment you run them with (Python 3.12.4 or newer). Until WBGeo is released on PyPI, there are two ways:

**A. You also work on WBGeo itself:** install your checkout of the [main repository](https://github.com/WBGeo/codebase) in editable mode, so changes to WBGeo take effect without reinstalling:

```bash
git clone https://github.com/WBGeo/codebase.git
cd codebase
python -m venv venv                  # then activate it
pip install -r requirements.txt      # the dependencies, incl. the extra package indexes
pip install -e . --no-deps           # WBGeo itself, editable
```

**B. You only want to run the case studies:** install WBGeo directly from GitHub. Two packages come from extra package indexes (CPU builds of PyTorch, and `py_api_wbgeo`):

```bash
pip install "wbgeo @ git+https://github.com/WBGeo/codebase.git" \
    --extra-index-url https://download.pytorch.org/whl/cpu \
    --extra-index-url https://git.rwth-aachen.de/api/v4/projects/129570/packages/pypi/simple
```

On Windows, the `sfepy` dependency needs a C compiler to build (see the [installation guide](https://wbgeo.github.io/)). The GOLEM simulations (Groß Schönebeck, Kleinzeche simple model) additionally need Docker.

## Running the scripts

Clone this repository and run a script with the environment from above, e.g.

```bash
python Kleinzeche/Kleinzeche_simple_model.py
```

All paths are relative to the script itself, so the working directory does not matter. The scripts are split into cells (`#%%`); to run them cell by cell in an interactive console (e.g. PyCharm, VS Code), start the console in the root of this repository or in the case study's folder.

The documentation of all components is at https://wbgeo.github.io/.

## Licence

European Union Public Licence v1.2, as for WBGeo (see [LICENSE](LICENSE)).
