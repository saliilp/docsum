import os
from typing import Optional

_openai_client = None


def get_openai_client():
	global _openai_client
	if _openai_client is not None:
		return _openai_client
	api_key = os.getenv("OPENAI_API_KEY")
	if not api_key:
		return None
	try:
		from openai import OpenAI
		_openai_client = OpenAI(api_key=api_key)
		return _openai_client
	except Exception:
		return None