import os
import uuid
import shutil
import json
import time
from datetime import datetime
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from .models import SessionCreateReq, SessionCreateResp, ReportModel, ScoresModel
from .utils import transcribe_audio, analyze_transcript

app = FastAPI(
    title="AI Mock Interview System",
    description="Record interviews, analyze speech/text, and get quantitative feedback",
    version="0.1.0"
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_DIR = os.path.join(os.path.dirname(__file__), "../../data")
os.makedirs(DATA_DIR, exist_ok=True)

class AnalysisTask(BaseModel):
    session_id: str

def analyze_audio_task(session_id: str, audio_path: str):
    """Background task: transcribe and analyze audio."""
    try:
        session_path = os.path.join(DATA_DIR, session_id)
        
        # Transcribe
        transcript_result = transcribe_audio(audio_path)
        transcript_text = transcript_result.get('text', '')
        
        # Analyze
        analysis_start = time.time()
        report_data = analyze_transcript(transcript_text, audio_path)
        analysis_time = time.time() - analysis_start
        
        # Save report
        report = {
            'transcript': transcript_text,
            'scores': report_data['scores'],
            'feedback': report_data['feedback'],
            'metadata': {**report_data['metadata'], 'analysis_duration_sec': round(analysis_time, 2)},
            'timestamp': datetime.utcnow().isoformat()
        }
        
        report_file = os.path.join(session_path, 'report.json')
        with open(report_file, 'w', encoding='utf-8') as rf:
            json.dump(report, rf, ensure_ascii=False, indent=2)
        
        # Mark as complete
        with open(os.path.join(session_path, 'status.txt'), 'w') as sf:
            sf.write('complete')
    
    except Exception as e:
        error_file = os.path.join(session_path, 'error.txt')
        with open(error_file, 'w') as ef:
            ef.write(str(e))
        print(f"Analysis error: {e}")

@app.post('/api/sessions', response_model=SessionCreateResp)
async def create_session(body: SessionCreateReq = None):
    """Create a new interview session."""
    if body is None:
        body = SessionCreateReq()
    
    sid = str(uuid.uuid4())
    session_path = os.path.join(DATA_DIR, sid)
    os.makedirs(session_path, exist_ok=True)
    
    # Save session metadata
    session_meta = {
        'session_id': sid,
        'interview_type': body.interview_type,
        'question': body.question,
        'created_at': datetime.utcnow().isoformat(),
        'status': 'created'
    }
    with open(os.path.join(session_path, 'session.json'), 'w', encoding='utf-8') as f:
        json.dump(session_meta, f, indent=2)
    
    return SessionCreateResp(
        session_id=sid,
        interview_type=body.interview_type,
        question=body.question,
        created_at=datetime.utcnow()
    )

@app.post('/api/sessions/{session_id}/upload')
async def upload_audio(session_id: str, file: UploadFile = File(...), background_tasks: BackgroundTasks = None):
    """Upload audio for a session; triggers async analysis."""
    session_path = os.path.join(DATA_DIR, session_id)
    if not os.path.exists(session_path):
        raise HTTPException(status_code=404, detail='Session not found')
    
    # Save audio
    audio_path = os.path.join(session_path, 'answer.wav')
    with open(audio_path, 'wb') as f:
        shutil.copyfileobj(file.file, f)
    
    # Mark status as processing
    with open(os.path.join(session_path, 'status.txt'), 'w') as sf:
        sf.write('processing')
    
    # For MVP: run synchronously; in production use Celery/RQ
    analyze_audio_task(session_id, audio_path)
    
    return JSONResponse(
        status_code=202,
        content={
            'message': 'Audio uploaded and processing',
            'session_id': session_id,
            'status': 'processing'
        }
    )

@app.get('/api/sessions/{session_id}/report')
async def get_report(session_id: str):
    """Retrieve analysis report for a session."""
    session_path = os.path.join(DATA_DIR, session_id)
    if not os.path.exists(session_path):
        raise HTTPException(status_code=404, detail='Session not found')
    
    # Check status
    status_file = os.path.join(session_path, 'status.txt')
    if os.path.exists(status_file):
        with open(status_file, 'r') as sf:
            status = sf.read().strip()
    else:
        status = 'unknown'
    
    if status == 'processing':
        raise HTTPException(status_code=202, detail='Analysis still processing')
    
    if status == 'error':
        error_file = os.path.join(session_path, 'error.txt')
        with open(error_file, 'r') as ef:
            error_msg = ef.read()
        raise HTTPException(status_code=500, detail=f'Analysis failed: {error_msg}')
    
    # Return report
    report_file = os.path.join(session_path, 'report.json')
    if not os.path.exists(report_file):
        raise HTTPException(status_code=404, detail='Report not ready')
    
    with open(report_file, 'r', encoding='utf-8') as rf:
        return JSONResponse(content=json.load(rf))

@app.get('/api/sessions/{session_id}')
async def get_session(session_id: str):
    """Get session metadata and status."""
    session_path = os.path.join(DATA_DIR, session_id)
    if not os.path.exists(session_path):
        raise HTTPException(status_code=404, detail='Session not found')
    
    session_file = os.path.join(session_path, 'session.json')
    if os.path.exists(session_file):
        with open(session_file, 'r', encoding='utf-8') as f:
            session_meta = json.load(f)
        
        # Get current status
        status_file = os.path.join(session_path, 'status.txt')
        if os.path.exists(status_file):
            with open(status_file, 'r') as sf:
                session_meta['status'] = sf.read().strip()
        
        return JSONResponse(content=session_meta)
    
    raise HTTPException(status_code=404, detail='Session metadata not found')

@app.delete('/api/sessions/{session_id}')
async def delete_session(session_id: str):
    """Delete a session and all associated data."""
    session_path = os.path.join(DATA_DIR, session_id)
    if os.path.exists(session_path):
        shutil.rmtree(session_path)
        return JSONResponse(content={'message': 'Session deleted', 'session_id': session_id})
    raise HTTPException(status_code=404, detail='Session not found')

@app.get('/api/health')
async def health_check():
    """Health check endpoint."""
    return {'status': 'ok', 'timestamp': datetime.utcnow().isoformat()}
