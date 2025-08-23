import os
import subprocess
import tempfile
from typing import Optional, List

from app.utils.openai_client import get_openai_client


def _extract_audio(input_video: str, out_wav: str):
	cmd = [
		"ffmpeg", "-y",
		"-i", input_video,
		"-vn",
		"-ac", "1",
		"-ar", "16000",
		out_wav,
	]
	subprocess.run(cmd, check=True)


def transcribe_audio(input_video: str) -> str:
	client = get_openai_client()
	if client is not None:
		# Use OpenAI transcription
		with tempfile.TemporaryDirectory() as td:
			audio_path = os.path.join(td, "audio.wav")
			_extract_audio(input_video, audio_path)
			with open(audio_path, "rb") as f:
				res = client.audio.transcriptions.create(
					model="whisper-1",
					file=f,
				)
				return res.text
	# Fallback to local whisper
	try:
		import whisper
		with tempfile.TemporaryDirectory() as td:
			audio_path = os.path.join(td, "audio.wav")
			_extract_audio(input_video, audio_path)
			model = whisper.load_model("small")
			result = model.transcribe(audio_path)
			return result.get("text", "")
	except Exception as e:
		raise RuntimeError(f"Transcription failed: {e}")