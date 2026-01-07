import os
import time
try:
    import whisper
except Exception:
    whisper = None
try:
    import librosa
    import soundfile as sf
except Exception:
    librosa = None
    sf = None
import numpy as np

KEY_TERMS = {
    'algorithm': 10, 'data structure': 10, 'complexity': 8, 'optimization': 8, 
    'trade-off': 9, 'latency': 8, 'throughput': 8, 'scalability': 10,
    'caching': 8, 'database': 6, 'api': 6, 'architecture': 10, 'design': 5
}

def transcribe_audio(path: str) -> dict:
    """Transcribe audio using Whisper if available; fallback to placeholder."""
    start_time = time.time()
    transcript_text = 'This is a placeholder transcript. In a real run, install whisper and ffmpeg.'
    confidence = 0.0
    
    if whisper is not None:
        try:
            model = whisper.load_model('base')
            result = model.transcribe(path)
            transcript_text = result.get('text', '').strip()
            confidence = 0.85  # approximate
        except Exception as e:
            print(f'Whisper error: {e}')
    
    elapsed = time.time() - start_time
    return {
        'text': transcript_text,
        'confidence': confidence,
        'elapsed': elapsed
    }

def extract_prosody_features(path: str) -> dict:
    """Extract prosody features from audio: speaking rate, pause durations, energy variation."""
    features = {
        'speaking_rate': 0.0,
        'pause_ratio': 0.0,
        'energy_variation': 0.0,
        'pitch_variation': 0.0
    }
    
    if librosa is None:
        return features
    
    try:
        y, sr = librosa.load(path, sr=16000)
        duration = librosa.get_duration(y=y, sr=sr)
        
        # energy feature
        S = librosa.feature.melspectrogram(y=y, sr=sr)
        energy = librosa.power_to_db(S, ref=np.max)
        features['energy_variation'] = float(np.std(energy))
        
        # speaking rate: estimate from onset strength
        onset_env = librosa.onset.onset_strength(y=y, sr=sr)
        onsets = librosa.onset.onset_detect(onset_env=onset_env)
        speaking_rate = len(onsets) / max(duration, 0.1)
        features['speaking_rate'] = float(min(speaking_rate / 10, 1.0))  # normalize
        
        # pause detection via silence
        S_db = librosa.power_to_db(librosa.feature.melspectrogram(y=y, sr=sr))
        threshold = np.mean(S_db) - 10
        silence_frames = np.mean(S_db[0] < threshold)
        features['pause_ratio'] = float(silence_frames)
        
    except Exception as e:
        print(f'Prosody extraction error: {e}')
    
    return features

def analyze_transcript(transcript: str, audio_path: str = None) -> dict:
    """Score transcript across communication, content, confidence, technical depth."""
    words = transcript.split()
    length = len(words)
    
    # Text-based scoring
    lower_text = transcript.lower()
    tech_matches = sum(KEY_TERMS.get(k, 5) for k in KEY_TERMS if k in lower_text)
    
    # content score: key terms + length + structure signals
    content_score = min(100, int(20 + tech_matches * 3 + min(length, 200) / 200 * 40))
    
    # communication score: word length variety, sentence structure
    if words:
        avg_word_len = np.mean([len(w) for w in words])
        word_len_var = np.std([len(w) for w in words])
    else:
        avg_word_len, word_len_var = 0, 0
    
    # clarity: balance of short and long words
    clarity_score = max(20, min(100, 70 - abs(5 - avg_word_len) * 5 + min(word_len_var, 5) * 5))
    communication_score = int(clarity_score)
    
    # confidence: hedging, question marks, assertiveness
    hedges = ['maybe', 'perhaps', 'sort of', 'kind of', 'i think', 'i guess', 'um', 'uh']
    hedge_count = sum(lower_text.count(h) for h in hedges)
    question_count = transcript.count('?')
    exclamation_count = transcript.count('!')
    
    confidence_score = max(10, 100 - hedge_count * 8 - question_count * 5 + exclamation_count * 10)
    confidence_score = int(min(100, confidence_score))
    
    # technical depth: key term weighting + structure
    technical_score = min(100, int(30 + tech_matches * 4 + (length > 80) * 20))
    
    # prosody adjustment (if audio available)
    prosody = {}
    if audio_path and os.path.exists(audio_path):
        prosody = extract_prosody_features(audio_path)
        # boost confidence if speaking rate is good (not too fast/slow)
        if 0.3 < prosody.get('speaking_rate', 0) < 0.8:
            confidence_score = min(100, int(confidence_score + 15))
        # reduce confidence if too many pauses
        if prosody.get('pause_ratio', 0) > 0.3:
            confidence_score = max(10, int(confidence_score - 10))
    
    # Generate feedback
    feedback = []
    
    # Content feedback
    if content_score < 40:
        feedback.append('✗ Add more specific examples and technical depth. Reference concrete technologies or frameworks.')
    elif content_score < 70:
        feedback.append('◐ Good foundation; expand with more technical examples and edge cases.')
    else:
        feedback.append('✓ Strong technical content with relevant examples. Consider discussing tradeoffs.')
    
    # Communication feedback
    if communication_score < 50:
        feedback.append('✗ Use simpler, shorter sentences for clarity. Avoid overly complex word choices.')
    elif communication_score < 75:
        feedback.append('◐ Clear phrasing overall. Vary sentence structure to maintain engagement.')
    else:
        feedback.append('✓ Excellent clarity and articulation.')
    
    # Confidence feedback
    if confidence_score < 50:
        feedback.append('✗ Reduce hedging language ("maybe", "I think"). Speak with conviction.')
    elif confidence_score < 75:
        feedback.append('◐ Generally confident, but watch for filler words. Use pauses effectively.')
    else:
        feedback.append('✓ Strong delivery with confident phrasing.')
    
    # Technical depth feedback
    if technical_score < 50:
        feedback.append('✗ Strengthen technical vocabulary. Use domain-specific terms accurately.')
    elif technical_score < 75:
        feedback.append('◐ Solid technical foundation. Discuss complexity analysis and optimization.')
    else:
        feedback.append('✓ Excellent technical depth and terminology usage.')
    
    return {
        'scores': {
            'communication': communication_score,
            'content': content_score,
            'confidence': confidence_score,
            'technical_depth': technical_score
        },
        'feedback': feedback,
        'metadata': {
            'word_count': length,
            'matched_keywords': sum(1 for k in KEY_TERMS if k in lower_text),
            'avg_word_length': round(avg_word_len, 2),
            'hedge_words_detected': hedge_count,
            'prosody': prosody
        }
    }
