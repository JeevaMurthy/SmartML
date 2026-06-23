from fastapi import FastAPI, UploadFile, File
import pandas as pd

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Welcome to SmartML Backend"}

@app.post("/column-analysis")
async def column_analysis(file: UploadFile = File(...)):
    df = pd.read_csv(file.file)

    analysis = []

    for col in df.columns:
        analysis.append({
            "column": col,
            "datatype": str(df[col].dtype),
            "missing_values": int(df[col].isnull().sum()),
            "unique_values": int(df[col].nunique())
        })

    return analysis