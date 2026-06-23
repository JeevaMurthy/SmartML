from fastapi import FastAPI, UploadFile, File
import pandas as pd

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Welcome to SmartML Backend"}

@app.post("/upload")
async def upload_dataset(file: UploadFile = File(...)):
    df = pd.read_csv(file.file)

    return {
        "rows": len(df),
        "columns": len(df.columns),
        "column_names": list(df.columns)
    }