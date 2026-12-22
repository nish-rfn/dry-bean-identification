# Dry Bean Variety Identification System

CCS4602 Machine Learning group project. A Multi-Layer Perceptron identifies seven dry bean varieties from measurements, and a Streamlit app uses the saved model.

Live app: https://dry-bean-identification.streamlit.app

## Set up (once, on each computer)

Python 3.13, in PowerShell, from this folder:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

Do not copy `.venv` between computers. Create it again with the commands above.

## Run

| What | Command |
|---|---|
| Open the app | `.venv\Scripts\python -m streamlit run app.py --server.address localhost` |
| Run the tests | `.venv\Scripts\python -m pytest -v` |
| Redo the data exploration | `.venv\Scripts\python explore.py` |
| Retrain all configurations | `.venv\Scripts\python train.py` (about 1.5 minutes) |

The app only loads `model.joblib`. It never trains.

## Files

| File | Purpose |
|---|---|
| `beans.py` | Feature list, feature formulas and input checks, shared by everything else |
| `explore.py` | Dataset checks and figures for Chapter 2 |
| `train.py` | Preprocessing, five MLP configurations, evaluation, saved model (Chapters 3 and 4) |
| `app.py` | The application (Chapter 5) |
| `bean_view.py` | Drawing of the bean, probability bars and page style used by the application |
| `test_app.py` | Automated tests (Chapter 5) |
| `plotstyle.py` | Shared look of the figures |
| `model.joblib` | Final model with its scaler, label encoder and valid input ranges |
| `outputs/` | Figures and result tables for the report |

Only open a `model.joblib` that your own group made: loading one can run code.

## Dataset

Dry Bean [Dataset]. (2020). UCI Machine Learning Repository. https://doi.org/10.24432/C50S4B (CC BY 4.0)

Koklu, M., & Ozkan, I. A. (2020). Multiclass classification of dry beans using computer vision and machine learning techniques. *Computers and Electronics in Agriculture, 174*, 105507. https://doi.org/10.1016/j.compag.2020.105507
