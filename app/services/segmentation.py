import math
from typing import List

from app.models.schemas import Segment
from app.utils.openai_client import get_openai_client


SYSTEM_PROMPT = (
	"You are a helpful editor. Given a transcript, find 5-10 highly engaging, self-contained short segments."
	" Each segment should include a title, a concise summary, and start/end times in seconds."
	" Prefer segments that hook early and end on a crisp insight."
)


def _ai_segments(transcript: str, desired_count: int) -> List[Segment]:
	client = get_openai_client()
	if client is None:
		raise RuntimeError("No OpenAI client")
	prompt = (
		"Transcript:\n" + transcript[:16000] + "\n\n"
		"Return JSON array with objects: {start_s:number, end_s:number, title:string, summary:string}."
		f" Aim for {desired_count} segments, 20-90 seconds each."
	)
	res = client.chat.completions.create(
		model="gpt-4o-mini",
		messages=[
			{"role": "system", "content": SYSTEM_PROMPT},
			{"role": "user", "content": prompt},
		],
		response_format={"type": "json_object"} if hasattr(client, 'chat') else None,
	)
	text = res.choices[0].message.content
	import json
	try:
		obj = json.loads(text)
		arr = obj if isinstance(obj, list) else obj.get("segments", [])
		segments: List[Segment] = []
		for item in arr:
			segments.append(Segment(
				start_s=float(item["start_s"]),
				end_s=float(item["end_s"]),
				title=str(item.get("title", "Clip")),
				summary=str(item.get("summary", "")),
			))
		return segments[:desired_count]
	except Exception:
		raise RuntimeError("Failed to parse AI segments")


def _heuristic_segments(transcript: str, desired_count: int) -> List[Segment]:
	words = transcript.split()
	words_per_second = 2.5
	min_len = 20
	max_len = 90
	approx_total_seconds = len(words) / words_per_second
	chunk_len = max(min_len, min(max_len, approx_total_seconds / max(1, desired_count)))
	segments: List[Segment] = []
	start = 0.0
	while start < approx_total_seconds and len(segments) < desired_count:
		end = min(approx_total_seconds, start + chunk_len)
		idx_start = int(start * words_per_second)
		idx_end = int(end * words_per_second)
		chunk_words = words[idx_start:idx_end]
		title = "Key Moment"
		summary = " ".join(chunk_words[:40]) + ("..." if len(chunk_words) > 40 else "")
		segments.append(Segment(start_s=start, end_s=end, title=title, summary=summary))
		start = end
	return segments


def choose_segments(transcript: str, desired_count: int) -> List[Segment]:
	client = get_openai_client()
	if client is not None:
		try:
			segs = _ai_segments(transcript, desired_count)
			if segs:
				return segs[:desired_count]
		except Exception:
			pass
	return _heuristic_segments(transcript, desired_count)