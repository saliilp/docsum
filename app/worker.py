import os
import shutil
import threading
from typing import Optional, Dict, Any, List
from zipfile import ZipFile

from app.models.schemas import JobStatus, Segment
from app.services.video_io import download_youtube, probe_duration
from app.services.transcription import transcribe_audio
from app.services.segmentation import choose_segments
from app.services.clipping import export_clips
from app.services.social import generate_captions
from app.services.images import generate_thumbnails

_jobs: Dict[str, JobStatus] = {}
_job_lock = threading.Lock()
_results_dir = "/workspace/data"


def _set_status(job_id: str, **kwargs):
	with _job_lock:
		status = _jobs.get(job_id)
		if status is None:
			status = JobStatus(job_id=job_id, state="queued")
			_jobs[job_id] = status
		for k, v in kwargs.items():
			setattr(status, k, v)


def enqueue_job(job_id: str, youtube_url: Optional[str], upload_path: Optional[str], shorts_count: int, platforms: List[str]):
	_set_status(job_id, state="queued", message="Job enqueued", progress=0.0)
	thread = threading.Thread(target=_run_pipeline, args=(job_id, youtube_url, upload_path, shorts_count, platforms), daemon=True)
	thread.start()


def get_job_status(job_id: str) -> Optional[JobStatus]:
	with _job_lock:
		return _jobs.get(job_id)


def get_job_zip_path(job_id: str) -> Optional[str]:
	job_dir = f"{_results_dir}/{job_id}"
	zip_path = f"{job_dir}/result.zip"
	return zip_path if os.path.exists(zip_path) else None


def _run_pipeline(job_id: str, youtube_url: Optional[str], upload_path: Optional[str], shorts_count: int, platforms: List[str]):
	try:
		job_dir = f"{_results_dir}/{job_id}"
		os.makedirs(job_dir, exist_ok=True)
		_set_status(job_id, state="running", message="Preparing input", progress=0.05)

		# 1. Acquire video
		video_path = upload_path
		if youtube_url and not video_path:
			video_path = download_youtube(youtube_url, job_dir)
		if not video_path or not os.path.exists(video_path):
			raise RuntimeError("No video input available")

		# 2. Transcribe
		_set_status(job_id, message="Transcribing", progress=0.2)
		transcript = transcribe_audio(video_path)

		# 3. Segment selection
		_set_status(job_id, message="Selecting segments", progress=0.45)
		segments = choose_segments(transcript, desired_count=shorts_count)

		# 4. Clip export
		_set_status(job_id, message="Exporting clips", progress=0.7)
		clips = export_clips(video_path, segments, out_dir=f"{job_dir}/clips")

		# 5. Social captions
		_set_status(job_id, message="Generating captions", progress=0.82)
		captions = generate_captions(transcript, segments, platforms)

		# 6. Thumbnails
		_set_status(job_id, message="Generating thumbnails", progress=0.9)
		thumbs = generate_thumbnails(segments, out_dir=f"{job_dir}/thumbs")

		# 7. Package
		_set_status(job_id, message="Packaging", progress=0.96)
		meta_path = f"{job_dir}/meta.txt"
		with open(meta_path, "w", encoding="utf-8") as f:
			for i, seg in enumerate(segments):
				f.write(f"Segment {i+1}: {seg.title} [{seg.start_s:.2f}-{seg.end_s:.2f}]\n{seg.summary}\n\n")
			f.write("\n\nCaptions by platform:\n")
			for platform, items in captions.items():
				f.write(f"\n[{platform}]\n")
				for i, item in enumerate(items):
					f.write(f"{i+1}. {item}\n")

		zip_path = f"{job_dir}/result.zip"
		with ZipFile(zip_path, 'w') as zf:
			for root, _, files in os.walk(job_dir):
				for name in files:
					if name.endswith('.zip'):
						continue
					full = os.path.join(root, name)
					rel = os.path.relpath(full, job_dir)
					zf.write(full, arcname=rel)

		_set_status(job_id, state="completed", message="Done", progress=1.0, artifacts={"zip": zip_path})
	except Exception as e:
		_set_status(job_id, state="failed", message=str(e))