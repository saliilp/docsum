# AI Shorts Generator

Create 5–10 shorts from a long video (file upload or YouTube link), extract key topics, and generate ready-to-post captions and thumbnails for Facebook, Instagram, and LinkedIn.

## Features
- Accepts video upload or YouTube URL
- Transcribes audio (OpenAI Whisper API with local fallback)
- Identifies key topics and proposes 5–10 highlights
- Generates clips via ffmpeg (1080x1920 padded)
- Creates platform-optimized captions + hashtags
- Generates thumbnails (OpenAI Image API with Pillow fallback)
- Simple job API: submit, poll status, download zip

## Quickstart

1. System dependencies (Debian/Ubuntu):
```bash
sudo apt-get update -y && sudo apt-get install -y ffmpeg
```

2. Python deps:
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

3. Environment variables:
- `OPENAI_API_KEY` set to your key if you want cloud transcription, captions, and image gen.

4. Run the server:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

5. API usage
- Submit job:
```bash
curl -X POST "http://localhost:8000/api/process" \
  -F "shorts_count=7" \
  -F "platforms=facebook,instagram,linkedin" \
  -F "youtube_url=https://www.youtube.com/watch?v=..."
```
  or upload a file:
```bash
curl -X POST "http://localhost:8000/api/process" \
  -F "shorts_count=7" \
  -F "platforms=facebook,instagram,linkedin" \
  -F "file=@/path/to/video.mp4"
```
- Check status:
```bash
curl http://localhost:8000/api/status/{job_id}
```
- Download zip:
```bash
curl -L -o result.zip http://localhost:8000/api/download/{job_id}
```

## Notes
- Without `OPENAI_API_KEY`, the app falls back to local Whisper for transcription and simple heuristics for segments and captions.
- For best results, provide an OpenAI key.