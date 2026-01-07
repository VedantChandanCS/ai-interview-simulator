"""
Unit tests for analysis utilities.
"""
import pytest
from app.utils import analyze_transcript

def test_analyze_empty_transcript():
    """Test analysis with empty transcript."""
    result = analyze_transcript('')
    assert 'scores' in result
    assert result['scores']['communication'] < 50
    assert result['scores']['content'] < 50

def test_analyze_technical_content():
    """Test analysis with technical terms."""
    transcript = (
        "I designed a distributed cache system that optimizes data structure "
        "selection based on access patterns. The algorithm uses consistent hashing "
        "for load balancing and addresses latency issues through throughput optimization. "
        "This trade-off between complexity and performance is crucial for scalability."
    )
    result = analyze_transcript(transcript)
    assert result['scores']['technical_depth'] > 70
    assert result['scores']['content'] > 60
    assert len(result['feedback']) > 0

def test_analyze_weak_response():
    """Test analysis with weak/uncertain response."""
    transcript = "Maybe I think sort of like the algorithm kind of helps with things and stuff?"
    result = analyze_transcript(transcript)
    assert result['scores']['confidence'] < 50
    assert any('hedging' in f.lower() for f in result['feedback'])

def test_analyze_metadata():
    """Test metadata extraction."""
    transcript = "This is a test with five words."
    result = analyze_transcript(transcript)
    assert result['metadata']['word_count'] == 7
    assert 'avg_word_length' in result['metadata']
    assert 'hedge_words_detected' in result['metadata']

def test_feedback_generation():
    """Test that feedback is generated for all dimensions."""
    transcript = "I designed systems with algorithms and complex data structures efficiently."
    result = analyze_transcript(transcript)
    assert len(result['feedback']) >= 4  # One per dimension

if __name__ == '__main__':
    pytest.main([__file__, '-v'])
