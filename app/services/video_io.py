import os
import subprocess
from typing import Optional


def download_youtube(url: str, out_dir: str) -> str:
	os.makedirs(out_dir, exist_ok=True)
	out_tmpl = os.path.join(out_dir, "input.%(ext)s")
	cmd = [
		"yt-dlp",
		"-f", "bestvideo+bestaudio/best",
		"--merge-output-format", "mp4",
		"-o", out_tmpl,
		url,
	]
	subprocess.run(cmd, check=True)
	# Find resulting file
	for name in os.listdir(out_dir):
		if name.startswith("input."):
			return os.path.join(out_dir, name)
	raise RuntimeError("Download failed: output not found")


def probe_duration(video_path: str) -> float:
	cmd = [
		"ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", video_path
	]
	res = subprocess.run(cmd, check=True, capture_output=True, text=True)
	return float(res.stdout.strip())