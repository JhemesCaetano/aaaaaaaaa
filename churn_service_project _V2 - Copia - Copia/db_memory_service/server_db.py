# Arquivo: db_memory_service/server_db.py

from fastapi import FastAPI
import redis
from pydantic import BaseModel
from config import REDIS_URL
import json

app = FastAPI()
r = redis.from_url(REDIS_URL, decode_responses=True) # Adicionado decode_responses=True

class SessionData(BaseModel):
    session_id: str
    data: dict

# ... (outras rotas não mudam) ...

class Context(BaseModel):
    session_id: str
    owner: str

@app.post("/set_context")
def set_context(data: Context):
    key = f"{data.session_id}:CONTEXT"
    r.set(key, data.owner)
    return {"status": "ok", "session_id": data.session_id, "owner": data.owner}


@app.get("/get_context/{session_id}")
def get_context(session_id: str):
    key = f"{session_id}:CONTEXT"
    val = r.get(key)
    return {"session_id": session_id, "owner": val if val else None}


# --- ROTA DE DADOS DA SESSÃO CORRIGIDA ---

@app.post("/set_session_data")
def set_session_data(payload: SessionData):
    """
    Atualiza (faz o merge) dos dados de uma sessão específica, em vez de substituir.
    """
    key = f"{payload.session_id}:SESSION_DATA"
    
    # 1. Tenta obter os dados existentes no Redis
    existing_data_json = r.get(key)
    if existing_data_json:
        existing_data = json.loads(existing_data_json)
    else:
        existing_data = {}
        
    # 2. Atualiza o dicionário existente com os novos dados
    existing_data.update(payload.data)
    
    # 3. Salva o dicionário completo de volta no Redis
    r.set(key, json.dumps(existing_data))
    
    return {"status": "ok", "session_id": payload.session_id, "updated_data": existing_data}


@app.get("/get_session_data/{session_id}")
def get_session_data(session_id: str):
    """Recupera os dados de uma sessão específica."""
    key = f"{session_id}:SESSION_DATA"
    val = r.get(key)
    if val:
        data = json.loads(val)
        return {"session_id": session_id, "data": data}
    return {"session_id": session_id, "data": None}