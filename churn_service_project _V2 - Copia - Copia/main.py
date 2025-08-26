# Arquivo: main.py

from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn
import json
import requests
import os
import re

from common.session_data_tool import set_session_data, get_session_data

# URLs dos microserviços de workflow
SERVICE_FLOW_URL = os.getenv("SERVICE_FLOW_URL", "http://service_flow:8002/invoke")
CHURN_FLOW_URL = os.getenv("CHURN_FLOW_URL", "http://churn_flow:8001/invoke")

app = FastAPI(
    title="Customer Service AI Orchestrator",
    version="5.0.0"
)

class UserRequest(BaseModel):
    session_id: str
    mensagem: str

def route_and_invoke(session_id: str, last_message: str):
    """Decide qual workflow chamar e o invoca."""
    session_data = get_session_data(session_id)
    if session_data is None:
        session_data = {}
    
    context = session_data.get("context")
    customer_identified = "customer_details" in session_data

    if re.search(r'cancelar|cancelamento', last_message, re.IGNORECASE) and not customer_identified:
        print("--- ORQUESTRADOR: Intenção de cancelamento detectada. Roteando para Churn Flow para identificação. ---")
        url_to_invoke = CHURN_FLOW_URL
    elif context == "cancelamento":
        url_to_invoke = CHURN_FLOW_URL
    else:
        url_to_invoke = SERVICE_FLOW_URL

    print(f"--- ORQUESTRADOR: Invocando {url_to_invoke} ---")
    
    payload = {"input": {"session_id": session_id, "last_message": last_message}}
    response = requests.post(url_to_invoke, json=payload)
    response.raise_for_status()
    
    return response.json().get("output")

@app.post("/chat")
def chat_with_agent(request: UserRequest):
    """Recebe a mensagem e orquestra a cadeia de agentes até obter uma resposta para o usuário."""
    session_id = request.session_id
    last_message = request.mensagem
    
    while True:
        response_str = route_and_invoke(session_id, last_message)
        
        try:
            response_json = json.loads(response_str if response_str else "{}")
        except json.JSONDecodeError:
            response_json = {}

        # --- CORREÇÃO APLICADA AQUI ---
        # Define a variável que conterá o dicionário da resposta final.
        final_agent_response = None

        # Verifica se a resposta é uma lista e se não está vazia.
        if isinstance(response_json, list) and response_json:
            final_agent_response = response_json[0] # Pega o primeiro item (o dicionário)
        # Se já for um dicionário, usa diretamente.
        elif isinstance(response_json, dict):
            final_agent_response = response_json

        # Agora, a verificação é segura.
        if final_agent_response and final_agent_response.get("output"):
            print(f"--- ORQUESTRADOR: Resposta final obtida de {final_agent_response.get('agente')} ---")
            return {"session_id": session_id, "resposta": final_agent_response}
        
        print("--- ORQUESTRADOR: Transição silenciosa. Invocando próximo agente. ---")
        last_message = "Ok, entendi."


if __name__ == "__main__":
    # Configuração inicial para testes
    session_id = "conversa-terminal-001"
    set_session_data(session_id, {
        "context": None, 
        "reason": None, 
        "negotiation_state": "initial",
        # --- DADOS DO CLIENTE REMOVIDOS DAQUI ---
        # "customer_details": {"name": "João Silva", ...}, 
        "offers": [ # As ofertas podem continuar pré-carregadas para o teste
            {"id": "Oferta1", "descricao": "20% de desconto", "valor": 111.99},
            {"id": "Oferta2", "descricao": "Upgrade de velocidade", "valor": 139.99}
        ]
    })
    print(f"Dados de teste para a sessão '{session_id}' foram configurados (sem cliente pré-identificado).")
    uvicorn.run(app, host="0.0.0.0", port=8080)