# AI Mock Interview System — Requirements (MVP)

## Goals
- Provide mock interviews (live/recorded) that analyze speech and text and return quantitative scores and actionable feedback across: communication, content, confidence, technical depth.
- Minimal viable product (MVP): single-user local demo to record one answer, transcribe it, score it, and show feedback.

## Functional Requirements
- Interview flows: recorded interview where user records answers to prompts; later can play back and view feedback.
- Modalities: audio capture (required); text transcript (required); optional timestamps and word-level alignments.
- Scoring dimensions: communication (clarity, pace), content (relevance, completeness), confidence (prosody indicators), technical depth (use of technical terms, structure).
- Endpoints: create session, upload audio, request analysis, get report.
- Frontend: record audio, upload, show transcript and scores.

## Non-functional Requirements
- Local-first, runnable locally for demo.
- Simple JSON API with OpenAPI docs.
- Privacy: audio stored locally; provide session delete endpoint.

## Success metrics
- Accurate transcripts (depends on STT provider).
- Scores returned with explanation and examples.

## Minimal Data Formats
- Audio: WAV or webm/ogg multipart upload.
- Transcript: text with optional word timestamps.
- Report: JSON {scores: {communication, content, confidence, technical_depth}, feedback: [...], transcript: "..."}

## Constraints
- STT may use OpenAI Whisper (local or API) if available; otherwise a placeholder transcript will be returned.

## MVP Acceptance Criteria
- User can record audio in browser and upload it to server.
- Server returns a transcript and a JSON report with four numeric scores and short feedback.
- System runs locally with documented setup steps.
