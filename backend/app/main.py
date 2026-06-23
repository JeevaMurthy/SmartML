from fastapi import FastAPI, UploadFile, File
import pandas as pd
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATASET_PATH = os.path.join(
    BASE_DIR,
    "..",
    "..",
    "datasets"
)

os.makedirs(DATASET_PATH, exist_ok=True)
CURRENT_DATASET = os.path.join(DATASET_PATH, "current_dataset.csv")

def load_dataset():
    return pd.read_csv(CURRENT_DATASET)

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Welcome to SmartML Backend"}
@app.post("/upload")
async def upload_dataset(file: UploadFile = File(...)):
    df = pd.read_csv(file.file)
    df.to_csv(CURRENT_DATASET, index=False)

    return {
        "rows": len(df),
        "columns": len(df.columns),
        "column_names": list(df.columns)
    }

@app.get("/column-analysis")
async def column_analysis():
    df = load_dataset()

    analysis = []

    for col in df.columns:
        analysis.append({
            "column": col,
            "datatype": str(df[col].dtype),
            "missing_values": int(df[col].isnull().sum()),
            "unique_values": int(df[col].nunique())
        })

    return analysis

@app.get("/health-score")
async def health_score():
    df = load_dataset()

    total_cells = df.shape[0] * df.shape[1]

    missing_values = df.isnull().sum().sum()
    duplicates = df.duplicated().sum()

    missing_percentage = (missing_values / total_cells) * 100 if total_cells > 0 else 0
    duplicate_percentage = (duplicates / len(df)) * 100 if len(df) > 0 else 0

    health_score = 100 - missing_percentage - duplicate_percentage
    health_score = max(0, round(health_score, 2))

    return {
        "health_score": health_score,
        "rows": len(df),
        "columns": len(df.columns),
        "missing_values": int(missing_values),
        "duplicates": int(duplicates)
    }

@app.get("/dataset-preview")
async def dataset_preview():

    df = load_dataset()

    return {
        "rows": len(df),
        "columns": len(df.columns),
        "preview": df.head(5).to_dict(orient="records")
    }

@app.get("/missing-values-report")
async def missing_values_report():

    df = load_dataset()

    report = []

    for col in df.columns:
        missing = int(df[col].isnull().sum())

        if missing > 0:
            report.append({
                "column": col,
                "missing_values": missing,
                "missing_percentage": round(
                    (missing / len(df)) * 100, 2
                )
            })

    return report


@app.post("/remove-duplicates")
async def remove_duplicates():

    df = load_dataset()

    before = len(df)

    df = df.drop_duplicates()

    after = len(df)

    df.to_csv(CURRENT_DATASET, index=False)

    return {
        "rows_before": before,
        "rows_after": after,
        "duplicates_removed": before - after
    }