import asyncio
from typing import List, Optional
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import Transcription, init_db, get_db
from stt_engine import transcribe_pcm_chunk

app = FastAPI(title="Procucev Multilingual Real-Time STT")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    init_db()


# --- Pydantic Schemas ---
class TranscriptionCreate(BaseModel):
    title: Optional[str] = "Live Transcription"
    content: str
    detected_languages: Optional[str] = "multilingual"


class TranscriptionUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None


class TranscriptionResponse(BaseModel):
    id: int
    title: str
    content: str
    detected_languages: str
    created_at: str

    class Config:
        from_attributes = True


# --- Serve Frontend ---
@app.get("/")
def serve_ui():
    return FileResponse("../frontend/index.html")


# --- Real-Time WebSocket STT Endpoint ---
@app.websocket("/ws/transcribe")
async def websocket_transcribe(websocket: WebSocket):
    await websocket.accept()
    audio_buffer = bytearray()
    # 16kHz * 2 bytes/sample * 2.5 seconds = 80,000 bytes per inference window
    CHUNK_THRESHOLD = 16000 * 2 * 2.5

    try:
        while True:
            data = await websocket.receive_bytes()
            audio_buffer.extend(data)

            if len(audio_buffer) >= CHUNK_THRESHOLD:
                chunk_to_process = bytes(audio_buffer)
                audio_buffer.clear()

                # Run CPU-bound Whisper inference in a background thread
                text, lang = await asyncio.to_thread(
                    transcribe_pcm_chunk, chunk_to_process
                )
                if text:
                    await websocket.send_json({"text": text, "language": lang})

    except WebSocketDisconnect:
        # Flush remaining audio on disconnect
        if len(audio_buffer) > 8000:
            text, lang = await asyncio.to_thread(
                transcribe_pcm_chunk, bytes(audio_buffer)
            )
            if text:
                try:
                    await websocket.send_json({"text": text, "language": lang})
                except Exception:
                    pass

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "real-time-multilingual-stt"}
# --- CRUD Endpoints for Transcription History ---
@app.post("/api/transcriptions", response_model=TranscriptionResponse)
def create_transcription(item: TranscriptionCreate, db: Session = Depends(get_db)):
    record = Transcription(
        title=item.title or "Live Transcription",
        content=item.content,
        detected_languages=item.detected_languages or "multilingual",
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return {
        "id": record.id,
        "title": record.title,
        "content": record.content,
        "detected_languages": record.detected_languages,
        "created_at": record.created_at.isoformat(),
    }


@app.get("/api/transcriptions", response_model=List[TranscriptionResponse])
def list_transcriptions(db: Session = Depends(get_db)):
    records = db.query(Transcription).order_by(Transcription.created_at.desc()).all()
    return [
        {
            "id": r.id,
            "title": r.title,
            "content": r.content,
            "detected_languages": r.detected_languages,
            "created_at": r.created_at.isoformat(),
        }
        for r in records
    ]


@app.put("/api/transcriptions/{item_id}", response_model=TranscriptionResponse)
def update_transcription(
    item_id: int, payload: TranscriptionUpdate, db: Session = Depends(get_db)
):
    record = db.query(Transcription).filter(Transcription.id == item_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Transcription not found")

    if payload.title is not None:
        record.title = payload.title
    if payload.content is not None:
        record.content = payload.content

    db.commit()
    db.refresh(record)
    return {
        "id": record.id,
        "title": record.title,
        "content": record.content,
        "detected_languages": record.detected_languages,
        "created_at": record.created_at.isoformat(),
    }


@app.delete("/api/transcriptions/{item_id}")
def delete_transcription(item_id: int, db: Session = Depends(get_db)):
    record = db.query(Transcription).filter(Transcription.id == item_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Transcription not found")

    db.delete(record)
    db.commit()
    return {"status": "deleted", "id": item_id}