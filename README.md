# Automatic News & Document Clusterer (K-Means)

**DocCluster** is a web-based application that accepts multiple text documents or
news articles and automatically groups them into topic-based clusters using
TF-IDF vectorization and the K-Means clustering algorithm.

The project is being built by a three-member university AI team. The current
stage provides the application shell, navigation, dark theme, and a fully
functional Documents page. The clustering engine and result pages are not
implemented yet.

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

## Environment Setup

Run these commands from the project root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

`source .venv/bin/activate` is the activation command for Fedora/Linux
(bash/zsh). To leave the environment, run `deactivate`.

Confirm the interpreter and CLI tools:

```bash
python --version
python -m pip --version
streamlit --version
pytest --version
```

## Running the Application

Start the app from the project root with the virtual environment active:

```bash
streamlit run app.py
```

Streamlit prints a local URL (by default <http://localhost:8501>). The sidebar
provides access to Overview, Documents, Clustering, Visualization, Explore &
Search, and Evaluation & Export.

## Running Tests

```bash
pytest
```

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
├── components/
│   ├── __init__.py
│   ├── document_table.py       # Summary, table, and detail components
│   ├── navigation.py           # Page registry
│   ├── sidebar.py              # Branding and version footer
│   ├── theme.py                # Dark theme with cyan accents
│   └── ui.py                   # Page headers, notices, empty states
├── pages/
│   ├── 1_Overview.py
│   ├── 2_Documents.py          # Fully implemented document workspace
│   ├── 3_Clustering.py         # Placeholder
│   ├── 4_Visualization.py      # Placeholder
│   ├── 5_Explore_Search.py     # Placeholder
│   └── 6_Evaluation_Export.py  # Placeholder
├── data/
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
- Dark theme with cyan accents and shared UI components
- Documents page: TXT/CSV upload, manual headline input, normalized document
  records, dataset summary, search, filters, pagination, details, and removal
- Unit tests for document management

Not started yet:

- Text preprocessing and TF-IDF vectorization
- Custom K-Means implementation (random and furthest-document initialization)
- Cluster visualization and SSE convergence charts
- Purity / Rand Index evaluation
- Search and retrieval over clustering results
- CSV report export

The next development stage is connecting the ML engine to the Clustering page.
