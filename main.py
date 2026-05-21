from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request

import os
import uuid
import json
import shutil

app = FastAPI()

UPLOAD_FOLDER = "uploads"
MAP_FILE = "file_map.json"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

templates = Jinja2Templates(directory="templates")

if not os.path.exists(MAP_FILE):
    with open(MAP_FILE, "w") as f:
        json.dump({}, f)


def load_map():

    try:
        with open(MAP_FILE, "r") as f:
            return json.load(f)

    except:
        return {}


def save_map(data):
    with open(MAP_FILE, "w") as f:
        json.dump(data, f)


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):

    return templates.TemplateResponse(
    request=request,
    name="index.html"
)


@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):

    share_code = str(uuid.uuid4())[:6].upper()

    unique_filename = (
        str(uuid.uuid4()) + "_" + file.filename
    )

    file_path = os.path.join(
        UPLOAD_FOLDER,
        unique_filename
    )

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    data = load_map()

    data[share_code] = {
        "path": file_path,
        "original_name": file.filename
    }

    save_map(data)

    return {
        "success": True,
        "share_code": share_code
    }


@app.post("/download")
async def download_file(code: str = Form(...)):

    data = load_map()

    if code not in data:
        return {
            "error": "Invalid code"
        }

    file_info = data[code]

    return FileResponse(
        path=file_info["path"],
        filename=file_info["original_name"]
    )