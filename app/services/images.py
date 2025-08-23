import os
from typing import List

from PIL import Image, ImageDraw, ImageFont

from app.models.schemas import Segment
from app.utils.openai_client import get_openai_client


def _ai_image(prompt: str, out_path: str) -> str:
	client = get_openai_client()
	if client is None:
		raise RuntimeError("No OpenAI client")
	# Use DALLE-like image generation
	res = client.images.generate(model="gpt-image-1", prompt=prompt, size="1024x1024")
	b64 = res.data[0].b64_json
	import base64
	data = base64.b64decode(b64)
	with open(out_path, "wb") as f:
		f.write(data)
	return out_path


def _fallback_image(text: str, out_path: str) -> str:
	img = Image.new("RGB", (1080, 1080), color=(20, 22, 26))
	draw = ImageDraw.Draw(img)
	try:
		font = ImageFont.truetype("DejaVuSans-Bold.ttf", 64)
	except Exception:
		font = ImageFont.load_default()
	wrap = []
	words = text.split()
	line = ""
	for w in words:
		test = (line + " " + w).strip()
		wlen = draw.textlength(test, font=font)
		if wlen < 1000:
			line = test
		else:
			wrap.append(line)
			line = w
	if line:
		wrap.append(line)
		y = 300
	for l in wrap[:5]:
		draw.text((60, y), l, font=font, fill=(240, 240, 240))
		y += 90
	img.save(out_path)
	return out_path


def generate_thumbnails(segments: List[Segment], out_dir: str) -> List[str]:
	os.makedirs(out_dir, exist_ok=True)
	outputs: List[str] = []
	client = get_openai_client()
	for idx, s in enumerate(segments, start=1):
		out = os.path.join(out_dir, f"thumb_{idx:02d}.png")
		prompt = f"Create a bold, high-contrast thumbnail for a short video titled '{s.title}'. Minimal text, striking colors."
		try:
			if client is not None:
				_ai_image(prompt, out)
			else:
				_fallback_image(s.title or "Clip", out)
		except Exception:
			_fallback_image(s.title or "Clip", out)
		outputs.append(out)
	return outputs