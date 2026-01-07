# AI Interview Simulator — Quick Reference

## ⚡ 30-Second Start

```powershell
# Terminal 1: Backend
cd c:\Users\admin\OneDrive\Desktop\ai-interview-simulator\backend
..\\.venv\\Scripts\\python.exe -m uvicorn app.main:app --reload --port 8000

# Terminal 2: Frontend
cd c:\Users\admin\OneDrive\Desktop\ai-interview-simulator
.venv\Scripts\python.exe -m http.server 3000 --directory frontend

# Browser
# http://localhost:3000
```

---

## 📊 Scoring Dimensions

| Dimension | Range | Measures | Examples |
|-----------|-------|----------|----------|
| **Communication** | 10–100 | Clarity, articulation, structure | Word variety, sentence complexity, filler words |
| **Content** | 10–100 | Relevance, completeness, depth | Technical terminology, examples, thoroughness |
| **Confidence** | 10–100 | Assertiveness, conviction | Hedging words ("maybe"), exclamations, speaking rate |
| **Technical Depth** | 10–100 | Expertise, rigor, system knowledge | Algorithm complexity, tradeoff discussion, precision |

**Typical Ranges for Good Responses**: 75–95 on each dimension

---

## 🔌 API Endpoints

```
POST   /api/sessions                    # Create session
GET    /api/sessions/{id}               # Get metadata
POST   /api/sessions/{id}/upload        # Upload audio
GET    /api/sessions/{id}/report        # Get analysis
DELETE /api/sessions/{id}               # Delete session
GET    /api/health                      # Health check
```

**Base URL**: `http://localhost:8000`  
**API Docs**: `http://localhost:8000/docs`

---

## 📁 Project Structure

```
ai-interview-simulator/
├── backend/
│   ├── app/
│   │   ├── main.py          (FastAPI endpoints)
│   │   ├── utils.py         (STT, analysis, scoring)
│   │   └── models.py        (Pydantic schemas)
│   ├── tests/               (Unit + integration tests)
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   └── index.html           (Single-page app)
├── data/                    (Session storage)
├── README.md                (Setup guide)
├── DEPLOYMENT.md            (Cloud deployment)
├── EXTENDING.md             (Phase 2+ features)
└── EXAMPLES.md              (Sample responses)
```

---

## 🧪 Sample Analysis Flow

```
Input:    "I designed a distributed cache using consistent hashing and 
           optimized throughput via compression achieving 3:1 ratio."

↓

STT:      ✓ Transcript extracted (confidence: 0.95)

↓

Analysis: 
  - Text:     16 words, avg 5.2 chars, 0 hedges, 5 keywords ✓
  - Prosody:  Speaking rate 0.65, energy variation 8.3
  - Scores:   Communication 87, Content 92, Confidence 88, Technical 95

↓

Feedback:
  ✓ Strong technical content with relevant examples.
  ✓ Excellent clarity and articulation.
  ✓ Strong delivery with confident phrasing.
  ✓ Excellent technical depth and terminology usage.

↓

Report:   JSON with scores, feedback, transcript, metadata
```

---

## ⚙️ Configuration

### Environment Variables (Optional)
```env
DATABASE_URL=postgresql://localhost/interview_db   # Future
AWS_S3_BUCKET=my-bucket                           # Future
OPENAI_API_KEY=sk-...                             # For Whisper API
```

### Default Settings
- **Port (Backend)**: 8000
- **Port (Frontend)**: 3000
- **Whisper Model**: base (~140 MB)
- **Language**: English (auto-detect)
- **Storage**: `./data/`

---

## 🔍 Debugging

### Check Backend Health
```bash
curl http://localhost:8000/api/health
```

### View API Docs
```
http://localhost:8000/docs
```

### Check Logs
```bash
# Backend (in terminal)
# Look for: "Uvicorn running on..."

# Frontend (in terminal)
# Look for: "Serving HTTP on..."
```

### Test STT Manually
```python
import whisper
model = whisper.load_model("base")
result = model.transcribe("test.wav")
print(result["text"])
```

---

## 📦 Dependencies

### Backend
- **fastapi**: Web framework
- **uvicorn**: ASGI server
- **pydantic**: Data validation
- **librosa**: Audio analysis
- **whisper**: Speech-to-text
- **numpy, scipy, soundfile**: Audio processing

### Frontend
- **Vanilla JS**: No build required
- **HTML5 MediaRecorder**: Audio capture
- **Fetch API**: HTTP requests

---

## 🚀 Quick Deployment

### Docker
```bash
docker-compose up -d
# Access: http://localhost:3000
```

### AWS
```bash
# See DEPLOYMENT.md for full instructions
aws ecr push ...
aws ecs create-service ...
```

### Kubernetes
```bash
kubectl apply -f deployment.yml
kubectl apply -f service.yml
# Access via LoadBalancer IP
```

---

## 📈 Performance Tips

| Optimization | Benefit | When to Use |
|--------------|---------|------------|
| Cache Whisper model | 2–5s faster | Production |
| Use Celery workers | Handle 1000+ concurrent | High traffic |
| Add Redis | 10x faster report retrieval | Scale users |
| Compress audio (S3) | 70% smaller files | Cloud storage |
| CDN for reports | 50% faster delivery | Global users |

---

## 🐛 Common Issues

| Issue | Solution |
|-------|----------|
| "Microphone access denied" | Check browser permissions |
| "Port already in use" | Kill process: `lsof -ti:8000` / `taskkill /pid ...` |
| "Whisper download hangs" | Check internet, manual download: `python -c "import whisper; whisper.load_model('base')"` |
| "Report not ready" (202) | Wait 5 sec, retry GET |
| "Audio file too large" | Max 500 MB; compress or split |
| "CORS error in browser" | Verify backend running on port 8000 |

---

## 📚 Learning Resources

| Topic | File |
|-------|------|
| Architecture | architecture.md |
| Setup (detailed) | README.md |
| Examples & scoring | EXAMPLES.md |
| Production deployment | DEPLOYMENT.md |
| Extending system | EXTENDING.md |
| Full implementation | SUMMARY.md |
| API reference | http://localhost:8000/docs |

---

## ✅ Pre-Flight Checklist

- [ ] Python 3.9+ installed (`python --version`)
- [ ] ffmpeg installed (`ffmpeg -version`)
- [ ] Virtual env created (`.venv/`)
- [ ] Dependencies installed (`pip install -r backend/requirements.txt`)
- [ ] Backend started (`uvicorn app.main:app --reload`)
- [ ] Frontend started (`python -m http.server 3000`)
- [ ] Browser can access http://localhost:3000
- [ ] Microphone access granted
- [ ] API docs working at http://localhost:8000/docs

---

## 🎯 Next Steps

1. **Record an interview** (http://localhost:3000)
2. **Review analysis** (scores, feedback, transcript)
3. **Explore API** (http://localhost:8000/docs)
4. **Read extending guide** (EXTENDING.md)
5. **Deploy to cloud** (DEPLOYMENT.md)

---

## 📞 Support

- **Errors?** Check terminal logs or browser console (F12)
- **Questions?** See README.md or DEPLOYMENT.md
- **Extending?** Check EXTENDING.md for Phase 2+ features
- **Deploying?** See DEPLOYMENT.md for cloud guides

---

**🎤 Ready to interview!** Start recording at http://localhost:3000

Last updated: January 7, 2026
