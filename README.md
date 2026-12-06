# Accident Severity Prediction

## Setup the Python environment

1. Open a terminal in the project folder.

2. Create the virtual environment:

```bash
python3 -m venv .venv
```

3. Activate it:

**Linux or macOS:**

```bash
source .venv/bin/activate
```

**Windows (Command Prompt):**

```bash
.venv\Scripts\activate
```

**Windows (PowerShell):**

```powershell
.venv\Scripts\Activate.ps1
```

4. Install the project requirements:

```bash
python -m pip install -r requirements.txt
```

5. Run a script while the environment is active:

```bash
python src/01_data_preparation/prepare_casualities.py
python src/01_data_preparation/prepare_casualties.py
python src/01_data_preparation/prepare_collisions.py
python src/01_data_preparation/prepare_vehicles.py
python src/01_data_preparation/prepare_guide.py
```

The matching notebooks are in `notebooks/01_decoding/`.

Raw source files are saved in `data/raw/`, decoded tables in `data/decoded/`, and clean tables in `data/processed/`.

## Project structure

```text
src/                        Python scripts
  01_decoding/              Add label columns from the code guide
  03_cleaning/              Clean the decoded tables
notebooks/                  Jupyter notebooks
  01_decoding/
  02_exploration/
  03_cleaning/
data/
  raw/                      Original downloaded files
  decoded/                  Decoded tables (stage 1 output)
  processed/                Clean tables (final output)
```
