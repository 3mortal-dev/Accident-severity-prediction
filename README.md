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
python src/01_data_decoding/decode_casualty.py
python src/01_data_decoding/decode_collision.py
python src/01_data_decoding/decode_vehicle.py
```

The matching notebooks are in `notebooks/01_data_decoding/`.

Raw source files are saved in `data/raw/`, and processed tables are saved in `data/processed/`.

## Project structure

```text
src/                        Python scripts
notebooks/                  Jupyter notebooks
```

```bash
deactivate
```
