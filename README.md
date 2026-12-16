# Automatic News & Document Clusterer (K-Means)

**DocCluster** is a web-based application that accepts multiple text documents or
news articles and automatically groups them into topic-based clusters using
TF-IDF vectorization and the K-Means clustering algorithm.

The project is being built by a three-member university AI team. The current
stage provides the application shell, six-page Streamlit interface, a fully
functional Documents page, and an optional, clearly labelled design preview.
The clustering engine and real result calculations are not implemented yet.

## Technology Stack

| Layer | Technology |
| --- | --- |
| Language | Python 3.15 |
| Web GUI | Streamlit |
| Numerical computing | NumPy, SciPy |
| Data handling | pandas |
| Machine learning utilities | scikit-learn (TF-IDF, metrics) |
| Visualization | Plotly |
| Testing | pytest |
| Environment | `venv` + pip |
| Version control | Git / GitHub |
| Editor | Visual Studio Code (Python, Pylance, Debugpy) |

## Prerequisites

### Fedora Linux

- Fedora Linux (developed and verified on Fedora 45)
- Python 3.15 with `python3-venv` and pip available
- Git
- Visual Studio Code with the recommended extensions

On Fedora, the Python tooling can be installed with:

```bash
sudo dnf install python3 python3-pip python3-devel git
```

Verify the interpreter before starting:

```bash
python3 --version
python3 -m pip --version
```

### Windows 11

- Windows 11
- Python 3.15 installed and available on `PATH` (the [python.org](https://www.python.org/downloads/) installer works well; enable **Add python.exe to PATH**)
- Git for Windows
- Visual Studio Code with the recommended extensions

Verify the interpreter before starting (PowerShell or Command Prompt):

```powershell
py -3.15 --version
py -3.15 -m pip --version
```

If `py -3.15` is not available, use `python --version` and confirm it reports Python 3.15.

## Environment Setup

### Fedora Linux (bash/zsh)

Run these commands from the project root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

`source .venv/bin/activate` activates the virtual environment. To leave it, run `deactivate`.

Confirm the interpreter and CLI tools:

```bash
python --version
python -m pip --version
streamlit --version
pytest --version
```

### Windows 11 (PowerShell)

Run these commands from the project root:

```powershell
py -3.15 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks script activation, allow local scripts for your user account (one-time), then activate again:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\.venv\Scripts\Activate.ps1
```

Confirm the interpreter and CLI tools:

```powershell
python --version
python -m pip --version
streamlit --version
pytest --version
```

### Windows 11 (Command Prompt)

```bat
py -3.15 -m venv .venv
.\.venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
```

To leave the environment on Windows, run `deactivate`.

## Running the Application

Start the app from the project root with the virtual environment active:

```bash
streamlit run app.py
```

The same command works on Fedora and Windows 11 (PowerShell or Command Prompt) once the `.venv` is activated.

Streamlit prints a local URL (by default <http://localhost:8501>). The sidebar
provides access to Overview, Documents, Clustering, Visualization, Explore &
Search, and Evaluation & Export.

## Running Tests

```bash
pytest
```

The same command works on Fedora and Windows 11 with the virtual environment active.

Tests for document parsing, identifiers, search, and filtering live in
`tests/test_document_manager.py`. The document manager has no Streamlit
dependency, so the ML team can test and reuse it directly.

## Project Directory Structure

```text
document-clusterer/
├── app.py                      # Streamlit entry point and page shell
├── modules/
│   ├── __init__.py
│   ├── app_state.py            # Session-state keys and helpers
│   └── document_manager.py     # Parsing, normalization, search (no Streamlit)
├── assets/                     # Local logo, favicon, and Figtree font files
├── pages/
│   ├── 1_Overview.py
│   ├── 2_Documents.py          # TXT/CSV/manual import and corpus management
│   ├── 3_Clustering.py
│   ├── 4_Visualization.py
│   ├── 5_Explore_Search.py
│   └── 6_Evaluation_Export.py
├── ui/
│   ├── components.py           # Shared display components
│   ├── navigation.py           # Six-page navigation shell
│   ├── documents.py            # Document table and details
│   ├── charts.py               # Plotly chart builders
│   ├── preview.py              # Clearly labelled prototype data access
│   ├── theme.py                # Local font and CSS loading
│   └── styles/                 # Tokens, layout, components, animations
├── data/
│   ├── sample-preview.json     # Approved prototype records and chart frames
│   ├── samples/                # Bundled sample documents
│   └── test/                   # Local scratch test data
├── exports/                    # Generated CSV reports (contents ignored by Git)
│   └── .gitkeep
├── tests/
│   ├── __init__.py
│   └── test_document_manager.py
├── .streamlit/
│   └── config.toml             # Dark theme configuration
├── .vscode/
│   ├── settings.json
│   └── extensions.json
├── .venv/                      # Local virtual environment (ignored by Git)
├── requirements.txt
├── .gitignore
├── .python-version
└── README.md
```

## Development Status

Implemented:

- Application shell, sidebar navigation, and six routed pages
- Approved dark design system, local Figtree fonts, and shared UI components
- Documents page: TXT/CSV upload, manual headline input, normalized document
  records, dataset summary, search, filters, pagination, details, and removal
- Optional Design preview with fixed, clearly labelled sample results
- Unit tests for document management

Not started yet:

- Text preprocessing and TF-IDF vectorization
- Custom K-Means implementation (random and furthest-document initialization)
- Cluster visualization and SSE convergence charts
- Purity / Rand Index evaluation
- Search and retrieval over clustering results
- CSV report export

The next development stage is connecting the ML engine to the Clustering page.
