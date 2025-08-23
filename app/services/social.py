from typing import Dict, List

from app.models.schemas import Segment
from app.utils.openai_client import get_openai_client


def _ai_captions(transcript: str, segments: List[Segment], platforms: List[str]) -> Dict[str, List[str]]:
	client = get_openai_client()
	if client is None:
		raise RuntimeError("No OpenAI client")
	prompt = (
		"You are a social media manager. Given transcript highlights, craft concise, catchy captions with hashtags.\n"
		"Return a JSON object keyed by platform with an array of captions in the same order as segments.\n"
		"Platforms: " + ", ".join(platforms) + "\n"
		"Segments:\n" + "\n".join([f"- {s.title}: {s.summary}" for s in segments])
	)
	res = client.chat.completions.create(
		model="gpt-4o-mini",
		messages=[
			{"role": "system", "content": "Write platform-optimized captions with clear hooks and 3-6 relevant hashtags."},
			{"role": "user", "content": prompt},
		],
	)
	text = res.choices[0].message.content
	import json
	obj = json.loads(text)
	return {k: [str(x) for x in v] for k, v in obj.items()}


def _fallback_hashtags(summary: str) -> str:
	words = [w.strip('#,.!?').lower() for w in summary.split() if len(w) > 3]
	base = []
	for w in words[:6]:
		if w.isalpha():
			base.append('#' + w)
	if not base:
		base = ['#video', '#shorts']
	return ' '.join(base[:6])


def generate_captions(transcript: str, segments: List[Segment], platforms: List[str]) -> Dict[str, List[str]]:
	client = get_openai_client()
	if client is not None:
		try:
			return _ai_captions(transcript, segments, platforms)
		except Exception:
			pass
	captions: Dict[str, List[str]] = {}
	for p in platforms:
		items: List[str] = []
		for s in segments:
			hook = s.title if s.title else "Watch this!"
			ht = _fallback_hashtags(s.summary)
			if p == 'linkedin':
				items.append(f"{hook}\n\nKey insight: {s.summary[:120]}\n\n{ht}")
			else:
				items.append(f"{hook} — {s.summary[:100]} {ht}")
		captions[p] = items
	return captions