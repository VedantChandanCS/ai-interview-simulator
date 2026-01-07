# AI Mock Interview System

A full-stack system for conducting mock interviews with real-time speech-to-text transcription, comprehensive speech and text analysis, and quantitative scoring across four dimensions: **communication, content, confidence, and technical depth**.

## Features

- **Browser-based recording**: Use MediaRecorder to capture audio directly in the browser
- **Speech-to-text**: Integrates OpenAI Whisper (local or API) for accurate transcription
- **Prosody analysis**: Extracts acoustic features (pitch, energy, speaking rate, pauses) using librosa
- **Text analysis**: Evaluates semantic content, technical terminology, structure, and clarity
- **Quantitative scoring**: Returns 0–100 scores on four key dimensions
- **Actionable feedback**: Provides specific, improvement-focused suggestions
- **Session management**: Create, store, and delete interview sessions
- **RESTful API**: FastAPI with OpenAPI documentation
- **Local-first**: Runs entirely on your machine for privacy

## Architecture

```
Frontend (React/Vanilla JS) → FastAPI Backend → Analysis Pipeline
                                    ↓
                          STT (Whisper) + Text/Audio Analysis
                                    ↓
                          JSON Report (scores + feedback + transcript)
```

## Quick Start

### Prerequisites
- Python 3.9+
- Node.js (optional, for advanced frontend builds)
- ffmpeg (required for Whisper): `choco install ffmpeg` (Windows) or `brew install ffmpeg` (Mac)

### Setup

1. **Clone and navigate**:
```powershell
cd c:\Users\admin\OneDrive\Desktop\ai-interview-simulator
```

2. **Create Python virtual environment**:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

3. **Install dependencies**:
```powershell
pip install -r backend/requirements.txt
```

4. **Run backend** (in a terminal from the repo root):
```powershell
cd backend
uvicorn app.main:app --reload --port 8000
```

You should see:
```
Uvicorn running on http://127.0.0.1:8000
```

5. **Serve frontend** (in a second terminal, from repo root):
```powershell
python -m http.server 3000 --directory frontend
```

6. **Open in browser**:
```
http://localhost:3000
```

## Usage

1. **Record**: Click "Start Recording", speak your answer, click "Stop"
2. **Playback**: Listen to your recording
3. **Upload**: Click "Upload & Analyze" — backend processes the audio
4. **View Results**:
   - **Scores**: Communication, Content, Confidence, Technical Depth (each 0–100)
   - **Feedback**: Actionable improvement suggestions
   - **Transcript**: Full transcription of your answer
   - **Metadata**: Word count, keywords matched, speaking metrics

## API Endpoints

### Create Session
```
POST /api/sessions
Body: { "interview_type": "technical", "question": "..." }
Response: { "session_id": "...", "created_at": "..." }
```

### Upload Audio
```
POST /api/sessions/{session_id}/upload
Body: multipart file (audio/webm or audio/wav)
Response: { "status": "processing", "session_id": "..." }
```

### Get Report
```
GET /api/sessions/{session_id}/report
Response: { "transcript": "...", "scores": {...}, "feedback": [...] }
```

### Delete Session
```
DELETE /api/sessions/{session_id}
```

## Scoring Rubric

### Communication (0–100)
- Clarity of expression, word choice, sentence structure
- Penalized for overly complex phrasing
- Boosted by varied vocabulary and conciseness

### Content (0–100)
- Relevance to the question
- Use of technical terminology and domain-specific concepts
- Completeness of the answer
- Structured thinking (examples, tradeoffs)

### Confidence (0–100)
- Presence of hedging language ("maybe", "I think", "sort of")
- Use of assertive vs. questioning phrasing
- Speaking rate and pause patterns (from prosody analysis)

### Technical Depth (0–100)
- Density and accuracy of technical terms
- Discussion of complexity, tradeoffs, and optimization
- System design rigor and completeness

## Enabling Whisper (STT)

By default, if Whisper is not installed, the backend returns a placeholder transcript. To enable real transcription:

### Option 1: Install Whisper locally
```powershell
pip install openai-whisper
```

The first run downloads the "base" model (~140 MB). Subsequent runs use the cached model.

### Option 2: Use Whisper API (paid)
Modify `backend/app/utils.py` to call OpenAI's API instead of local Whisper.

## Extending the System

### Add Custom Interview Templates
Edit `frontend/index.html` to add new questions and interview types.

### Enhance Scoring
- Modify `backend/app/utils.py` to adjust keyword weights, thresholds, and rubric logic
- Add semantic embeddings (e.g., SentenceTransformers) for deeper content analysis
- Integrate LLM-based scoring (e.g., GPT-4 as judge)

### Scale to Production
- Replace local file storage with Postgres + S3
- Use Celery/RQ for async STT and analysis workers
- Add user authentication and multi-user sessions
- Deploy via Docker + Kubernetes or serverless (AWS Lambda, GCP Cloud Functions)

## Docker

Build and run the backend in a container:

```powershell
docker build -t ai-interview-backend backend
docker run -p 8000:8000 -v $pwd\data:/app/data ai-interview-backend
```

## Testing

Run backend tests (when added):
```powershell
pytest backend/tests/
```

## Privacy & Data

- **Audio storage**: Saved locally in `data/{session_id}/answer.wav`
- **Reports**: Stored as JSON in `data/{session_id}/report.json`
- **Deletion**: Use `DELETE /api/sessions/{session_id}` to permanently delete all session data

## Troubleshooting

### "Microphone access denied"
- Ensure your browser has microphone permissions
- Try a different browser (Chrome/Edge preferred for MediaRecorder)

### "Report not ready" after upload
- Backend may still be processing (especially first Whisper run, which downloads model)
- Check terminal for errors
- Try uploading a shorter audio clip

### Whisper download hangs
- First Whisper run downloads ~140 MB model
- Check internet connection
- Manually download: `python -c "import whisper; whisper.load_model('base')"`

## Contributing

Contributions welcome! Areas for improvement:
- Multi-language support
- Real-time speech visualization
- More sophisticated NLU (semantic embeddings, LLM scoring)
- Peer comparison & benchmarking
- Mobile app version

## License

MIT

## Support

For issues or questions, refer to the architecture and requirements docs, or open an issue on GitHub.
