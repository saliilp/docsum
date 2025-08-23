import os
import subprocess
from typing import List

from app.models.schemas import Segment


FILTER_PAD_9_16 = (
	"scale=w=1080:h=-2:force_original_aspect_ratio=decrease,"
	"pad=1080:1920:(1080-iw)/2:(1920-ih)/2:black"
)


def _format_time(seconds: float) -> str:
	# ffmpeg timestamp format
	ss = max(0.0, seconds)
	h = int(ss // 3600)
	m = int((ss % 3600) // 60)
	s = ss % 60
	return f"{h:02d}:{m:02d}:{s:06.3f}"


def export_clips(video_path: str, segments: List[Segment], out_dir: str) -> List[str]:
	os.makedirs(out_dir, exist_ok=True)
	outputs = []
	for idx, seg in enumerate(segments, start=1):
		start = _format_time(seg.start_s)
		duration = max(0.1, seg.end_s - seg.start_s)
		out = os.path.join(out_dir, f"clip_{idx:02d}.mp4")
		cmd = [
			"ffmpeg", "-y",
			"-ss", start,
			"-i", video_path,
			"-t", f"{duration:.3f}",
			"-vf", FILTER_PAD_9_16,
			"-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
			"-c:a", "aac", "-b:a", "128k",
			out,
		]
		subprocess.run(cmd, check=True)
		outputs.append(out)
	return outputs