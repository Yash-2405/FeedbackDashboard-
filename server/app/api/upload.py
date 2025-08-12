from fastapi import APIRouter, File, UploadFile
import os
import shutil

router = APIRouter()

@router.post('/upload/')
async def upload_file(file: UploadFile = File(...)):
    os.makedirs('uploads', exist_ok=True)
    out_path = os.path.join('uploads', file.filename)
    with open(out_path, 'wb') as f:
        content = await file.read()
        f.write(content)
    return {'filename': file.filename}
