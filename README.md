# Real-Time Multilingual Speech-to-Text

A real-time multilingual (English & Hindi) Speech-to-Text web application built with **FastAPI**, **WebSockets**, **faster-whisper**, and **Neon PostgreSQL**, featuring live audio streaming and persistent CRUD transcription history.

---

## Live Deployment & Health Check

- **Live Application:** https://real-time-multilingual-speech-to-text.onrender.com
- **Health Check Endpoint:** `GET /health` -> `{"status": "ok", "service": "real-time-multilingual-stt"}`

> **Note:** Hosted on Render's free tier (`512 MB` RAM). The service spins down after 15 minutes of inactivity and may take **30–60 seconds** to wake up on the first request.

---

## Tech Stack

- **Backend:** Python 3.12, FastAPI, Uvicorn, WebSockets
- **Speech-to-Text Engine:** `faster-whisper` (`tiny` model, multilingual auto-detection for Hindi & English)
- **Database:** PostgreSQL (Neon Serverless)
- **Frontend:** HTML5, CSS3, Vanilla JavaScript (Web Audio API / MediaRecorder + WebSocket client)
- **Deployment:** Docker on Render

---

## API & CRUD Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Serves the web frontend |
| `GET` | `/health` | Service health check |
| `WS` | `/ws/transcribe` | Streams live audio chunks and returns real-time transcription |
| `GET` | `/api/transcriptions` | Lists all saved transcriptions |
| `POST` | `/api/transcriptions` | Saves a new transcription record |
| `PUT` | `/api/transcriptions/{id}` | Updates an existing transcription title or text |
| `DELETE` | `/api/transcriptions/{id}` | Deletes a saved transcription |

---

## Local Setup

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/Lohith3350/Real-Time-Multilingual-Speech-to-Text.git](https://github.com/Lohith3350/Real-Time-Multilingual-Speech-to-Text.git)
   cd Real-Time-Multilingual-Speech-to-Text