# System Architecture (MVP)

Components:
- Frontend (static single-page): records audio via MediaRecorder, uploads to backend, displays transcript and report.
- Backend (FastAPI): session management, audio upload endpoint, analysis pipeline orchestration, stores results in local `data/` folder.
- STT adapter: optional local Whisper or fallback dummy.
- Analysis pipeline:
  - Text scoring: embeddings/keyword heuristics + optional LLM scoring wrapper.
  - Prosody analysis: extract speaking rate, pause durations (basic heuristics for MVP).
  - Aggregation: combine metrics into 0-100 scores and produce feedback.

Data flow:
1. Frontend POSTs an audio file to `/sessions/{id}/upload`.
2. Backend saves file, runs STT (sync for MVP), extracts features, computes scores, saves report.
3. Frontend polls `/sessions/{id}/report` to show results.

Storage:
- Local file storage for audio under `data/{session_id}/`.
- JSON report stored as `report.json` next to audio for demo.

Scalability notes (future):
- Move STT and analyzers to worker pool (Redis + Celery).
- Use Postgres for metadata and S3 for audio storage.

APIs (MVP):
- POST `/sessions` -> {session_id}
- POST `/sessions/{id}/upload` (multipart file) -> 202 accepted
- GET `/sessions/{id}/report` -> JSON report
- DELETE `/sessions/{id}` -> deletes session files
