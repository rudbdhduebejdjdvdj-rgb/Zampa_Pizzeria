import json, os, socket, sqlite3, subprocess, threading, time, urllib.request
from pathlib import Path
import cv2
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import FileResponse
from pydantic import BaseModel

ROOT=Path(__file__).resolve().parents[1]
WEB=ROOT/"web"; CFG=ROOT/"config"
HOST=os.getenv("OLLAMA_URL","http://127.0.0.1:11434").rstrip("/")
MODEL=os.getenv("OLLAMA_MODEL","qwen3:0.6b")
TIMEOUT=int(os.getenv("OLLAMA_TIMEOUT","120"))
TV_HOST=os.getenv("TV_HOST","192.168.0.156"); TV_PORT=int(os.getenv("TV_PORT","36669"))
CAMERA_INDEX=int(os.getenv("CAMERA_INDEX","0")); SYSTEM="Eres ULTRON, un asistente doméstico local que habla español. Sé claro y prudente. Nunca afirmes haber ejecutado una acción sin confirmación real. Pide confirmación para acciones sensibles."
DATA_DIR=ROOT/"ultron_data"
DATA_DIR.mkdir(exist_ok=True)
HISTORY_DB=DATA_DIR/"conversations.sqlite3"
CHAT_LOCK=threading.Lock()

def init_history_db():
    with sqlite3.connect(HISTORY_DB) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT NOT NULL CHECK(role IN ('user','assistant')),
            content TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")

def load_history():
    with sqlite3.connect(HISTORY_DB) as db:
        rows=db.execute(
            "SELECT role,content FROM messages ORDER BY id DESC LIMIT 40"
        ).fetchall()
    return [{"role":role,"content":content} for role,content in reversed(rows)]

def save_exchange(user_text, assistant_text):
    with sqlite3.connect(HISTORY_DB) as db:
        db.executemany(
            "INSERT INTO messages(role,content) VALUES(?,?)",
            [("user",user_text),("assistant",assistant_text)]
        )
        db.execute("""DELETE FROM messages WHERE id NOT IN
            (SELECT id FROM messages ORDER BY id DESC LIMIT 40)""")

init_history_db()
history=[{"role":"system","content":SYSTEM}]+load_history()
app=FastAPI(title="ULTRON",version="0.2.0")

class Message(BaseModel): message:str
class Text(BaseModel): text:str

def ollama_chat(message):
    with CHAT_LOCK:
        history.append({"role":"user","content":message})
        data=json.dumps({"model":MODEL,"messages":history,"stream":False,"options":{"temperature":0.4}}).encode()
        req=urllib.request.Request(HOST+"/api/chat",data=data,headers={"Content-Type":"application/json"})
        try:
            with urllib.request.urlopen(req,timeout=TIMEOUT) as r:
                answer=json.loads(r.read())["message"]["content"].strip()
            history.append({"role":"assistant","content":answer})
            if len(history)>41: del history[1:-40]
            save_exchange(message,answer)
            return answer
        except Exception:
            history.pop()
            raise

def tv_check():
    out={"host":TV_HOST,"port":TV_PORT,"reachable":False,"protocol_verified":False}
    try:
        with socket.create_connection((TV_HOST,TV_PORT),timeout=2):
            out.update(reachable=True,message="Puerto TCP accesible; falta validar emparejamiento y protocolo VIDAA.")
    except OSError as e: out["message"]=str(e)
    return out

def speak(text):
    subprocess.Popen(["say",text])

def load_rules():
    p=CFG/"automations.json"
    return json.loads(p.read_text()) if p.exists() else []

def run_phrase(text):
    normalized=" ".join(text.lower().split())
    for rule in load_rules():
        if normalized in [p.lower() for p in rule.get("phrases",[])]:
            results=[]
            for action in rule.get("actions",[]):
                if action.get("type")=="mac.say":
                    speak(str(action.get("text",""))); results.append("voz iniciada")
                elif action.get("type","").startswith("tv."):
                    results.append("Control VIDAA bloqueado hasta validar el protocolo de este modelo.")
                else: results.append("Acción no permitida.")
            return " ".join(results)
    return None

class Vision:
    def __init__(self):
        self.cap=None; self.running=False; self.thread=None
        self.sub=cv2.createBackgroundSubtractorMOG2(history=180,varThreshold=32,detectShadows=False)
        self.state={"running":False,"message":"Cámara apagada","motion_detected":False,"centroid":None}
        self.lock=threading.Lock()
    def start(self):
        if self.running:return self.state
        self.cap=cv2.VideoCapture(CAMERA_INDEX)
        if not self.cap.isOpened():
            self.cap.release(); self.cap=None; raise RuntimeError("No se pudo abrir la cámara; revisa permisos e índice.")
        self.running=True; self.state.update(running=True,message="Cámara activa; análisis local sin grabación")
        self.thread=threading.Thread(target=self.loop,daemon=True); self.thread.start(); return self.state
    def stop(self):
        self.running=False
        if self.thread and self.thread.is_alive():self.thread.join(timeout=2)
        if self.cap:self.cap.release();self.cap=None
        self.state.update(running=False,message="Cámara apagada");return self.state
    def loop(self):
        while self.running and self.cap:
            ok,frame=self.cap.read()
            if not ok:time.sleep(.1);continue
            frame=cv2.resize(frame,(320,180)); mask=self.sub.apply(frame); mask=cv2.medianBlur(mask,5)
            contours,_=cv2.findContours(mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
            cs=[c for c in contours if cv2.contourArea(c)>900]
            if cs:
                x,y,w,h=cv2.boundingRect(max(cs,key=cv2.contourArea)); point=(x+w//2,y+h//2)
                with self.lock:self.state.update(centroid=point,motion_detected=True,message="Movimiento detectado; sin clasificación de gestos")
            else:
                with self.lock:self.state.update(motion_detected=False,centroid=None,message="Cámara activa; esperando movimiento")
            time.sleep(.04)
    def status(self):
        with self.lock:return dict(self.state)
vision=Vision()

@app.get("/")
def index():return FileResponse(WEB/"index.html")
@app.get("/app.js")
def js():return FileResponse(WEB/"app.js",media_type="application/javascript")
@app.get("/styles.css")
def css():return FileResponse(WEB/"styles.css",media_type="text/css")
@app.get("/gestures.js")
def gestures_js():return FileResponse(WEB/"gestures.js",media_type="application/javascript")
def ollama_status():
    try:
        req=urllib.request.Request(HOST+"/api/tags")
        with urllib.request.urlopen(req,timeout=2) as response:
            payload=json.loads(response.read())
        names=[item.get("name","") for item in payload.get("models",[])]
        present=any(name==MODEL or name.startswith(MODEL+":") or name==MODEL+":latest" for name in names)
        return {"reachable":True,"model":MODEL,"model_available":present,"installed_models":names}
    except Exception as exc:
        return {"reachable":False,"model":MODEL,"model_available":False,"error":str(exc)}

@app.get("/api/status")
def status():
    import importlib.util
    return {"name":"ULTRON","version":"0.2.0","core":"running",
            "ollama":ollama_status(),"vision":vision.status(),
            "voice":{"mode":"push_to_talk","available":importlib.util.find_spec("faster_whisper") is not None,"wake_word":False},
            "tv":tv_check()}
@app.post("/api/chat")
def chat(body:Message):
    try:
        action=run_phrase(body.message)
        return {"answer":action if action is not None else ollama_chat(body.message)}
    except Exception as e:raise HTTPException(502,str(e))
@app.get("/api/chat/history")
def chat_history():
    with CHAT_LOCK:
        return {"messages":[item for item in history if item["role"]!="system"]}

@app.post("/api/chat/reset")
def reset():
    with CHAT_LOCK:
        history[:]=[{"role":"system","content":SYSTEM}]
        with sqlite3.connect(HISTORY_DB) as db: db.execute("DELETE FROM messages")
    return {"ok":True,"history_cleared":True}
@app.post("/api/speak")
def say_text(body:Text):
    try:speak(body.text);return {"ok":True}
    except Exception as e:raise HTTPException(500,str(e))


@app.post("/api/voice/transcribe")
async def voice_transcribe(file: UploadFile = File(...)):
    """Transcribe a short user-initiated browser recording, ask Qwen and speak the answer."""
    allowed = {".webm", ".wav", ".mp3", ".m4a", ".ogg", ".mp4"}
    suffix = Path(file.filename or "voice.webm").suffix.lower()
    if suffix not in allowed:
        raise HTTPException(415, "Formato de audio no compatible.")
    content = await file.read()
    if not content:
        raise HTTPException(400, "El archivo de audio está vacío.")
    if len(content) > 15 * 1024 * 1024:
        raise HTTPException(413, "El audio supera el límite de 15 MB.")
    import tempfile
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as temp:
            temp.write(content)
            temp_path = temp.name
        from ultron.voice import transcribe_audio
        transcript = transcribe_audio(temp_path)
        if not transcript:
            raise HTTPException(422, "No se ha reconocido voz en el audio.")
        action = run_phrase(transcript)
        answer = action if action is not None else ollama_chat(transcript)
        speak(answer)
        return {"transcript": transcript, "answer": answer, "spoken": True}
    except RuntimeError as exc:
        raise HTTPException(503, str(exc))
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(502, f"No se pudo procesar el audio: {exc}")
    finally:
        if temp_path and os.path.exists(temp_path):
            os.unlink(temp_path)
        await file.close()

@app.get("/api/tv/check")
def check_tv():return tv_check()
@app.post("/api/vision/start")
def start_vision():
    try:return vision.start()
    except Exception as e:raise HTTPException(500,str(e))
@app.post("/api/vision/stop")
def stop_vision():return vision.stop()
@app.get("/api/vision/status")
def vision_status():return vision.status()
@app.on_event("shutdown")
def shutdown():vision.stop()
