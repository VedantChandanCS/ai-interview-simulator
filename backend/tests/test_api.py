"""
Integration tests for the mock interview system.
"""
import pytest
import json
import tempfile
import os
from pathlib import Path
from fastapi.testclient import TestClient
from app.main import app, DATA_DIR

client = TestClient(app)

def test_health_check():
    """Test health endpoint."""
    resp = client.get('/api/health')
    assert resp.status_code == 200
    data = resp.json()
    assert data['status'] == 'ok'
    assert 'timestamp' in data

def test_create_session():
    """Test session creation."""
    resp = client.post('/api/sessions', json={
        'interview_type': 'technical',
        'question': 'Tell me about a system design challenge.'
    })
    assert resp.status_code == 200
    data = resp.json()
    assert 'session_id' in data
    assert data['interview_type'] == 'technical'
    assert data['question'] == 'Tell me about a system design challenge.'
    return data['session_id']

def test_get_session():
    """Test retrieving session metadata."""
    sid = test_create_session()
    resp = client.get(f'/api/sessions/{sid}')
    assert resp.status_code == 200
    data = resp.json()
    assert data['session_id'] == sid
    assert data['status'] == 'created'

def test_delete_session():
    """Test session deletion."""
    sid = test_create_session()
    resp = client.delete(f'/api/sessions/{sid}')
    assert resp.status_code == 200
    
    # Verify deletion
    resp = client.get(f'/api/sessions/{sid}')
    assert resp.status_code == 404

def test_upload_audio_not_found():
    """Test upload to non-existent session."""
    from io import BytesIO
    audio = BytesIO(b'fake audio data')
    resp = client.post(
        '/api/sessions/nonexistent/upload',
        files={'file': ('test.wav', audio, 'audio/wav')}
    )
    assert resp.status_code == 404

if __name__ == '__main__':
    pytest.main([__file__, '-v'])
