import os
import uuid
from typing import Optional, List
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

from app.models.schemas import JobStatus
from app.worker import enqueue_job, get_job_status, get_job_zip_path

router = APIRouter()


@router.post("/process", response_model=JobStatus)
async def process(
	shorts_count: int = Form(7),
	platforms: str = Form("facebook,instagram,linkedin"),
	youtube_url: Optional[str] = Form(None),
	file: Optional[UploadFile] = File(None),
):
	if not youtube_url and not file:
		raise HTTPException(status_code=400, detail="Provide either youtube_url or file")
	job_id = str(uuid.uuid4())
	platform_list: List[str] = [p.strip().lower() for p in platforms.split(",") if p.strip()]
	upload_path = None
	if file is not None:
		os.makedirs(f"/workspace/data/{job_id}", exist_ok=True)
		upload_path = f"/workspace/data/{job_id}/input_{file.filename}"
		with open(upload_path, "wb") as f:
			f.write(await file.read())
	enqueue_job(job_id=job_id, youtube_url=youtube_url, upload_path=upload_path, shorts_count=shorts_count, platforms=platform_list)
	return JobStatus(job_id=job_id, state="queued", message="Job enqueued")


@router.get("/status/{job_id}", response_model=JobStatus)
async def status(job_id: str):
	status = get_job_status(job_id)
	if status is None:
		raise HTTPException(status_code=404, detail="Job not found")
	return status


@router.get("/download/{job_id}")
async def download(job_id: str):
	zip_path = get_job_zip_path(job_id)
	if not zip_path or not os.path.exists(zip_path):
		raise HTTPException(status_code=404, detail="Zip not ready")
	return FileResponse(zip_path, filename=os.path.basename(zip_path))