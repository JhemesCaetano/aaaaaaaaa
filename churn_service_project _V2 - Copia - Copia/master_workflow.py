# Arquivo: master_workflow.py

from langgraph.graph import StateGraph, END
from typing import TypedDict, Optional
import requests
import os
import json

from common.session_data_tool import get_session_data

SERVICE_FLOW_URL = os.getenv("SERVICE_FLOW_URL", "http://localhost:8002/invoke")
CHURN_FLOW_URL = os.getenv("CHURN_FLOW_URL", "http://localhost:8001/invoke")

class MasterState(TypedDict):
    session_id: str
    last_message: str
    response: Optional[dict]

def invoke_service_flow(state: MasterState):
    """Faz uma chamada HTTP para o microserviço do Service Flow."""
    print("--- ROTEADO PARA: Service Flow Microservice ---")
    payload = {"input": {"session_id": state["session_id"], "last_message": state["last_message"]}}
    response = requests.post(SERVICE_FLOW_URL, json=payload)
    response.raise_for_status()
    state["response"] = response.json().get("output", {})
    return state

def invoke_churn_flow(state: MasterState):
    """Faz uma chamada HTTP para o microserviço do Churn Flow."""
    print("--- ROTEADO PARA: Churn Flow Microservice ---")
    payload = {"input": {"session_id": state["session_id"], "last_message": state["last_message"]}}
    response = requests.post(CHURN_FLOW_URL, json=payload)
    response.raise_for_status()
    state["response"] = response.json().get("output", {})
    return state

def route_to_workflow(state: MasterState):
    """Decide para qual microserviço de workflow a mensagem deve ser enviada."""
    session_data = get_session_data(state["session_id"])
    
    # --- CORREÇÃO APLICADA AQUI ---
    # Garante que, se a sessão for nova, tratamos como um dicionário vazio
    if session_data is None:
        session_data = {}
        
    context = session_data.get("context")

    print(f"--- ROTEADOR PRINCIPAL: Contexto='{context}' ---")
    if context == "cancelamento":
        return "invoke_churn_flow"
    else:
        return "invoke_service_flow"

workflow = StateGraph(MasterState)

workflow.add_node("invoke_service_flow", invoke_service_flow)
workflow.add_node("invoke_churn_flow", invoke_churn_flow)

workflow.set_conditional_entry_point(
    route_to_workflow,
    {
        "invoke_service_flow": "invoke_service_flow",
        "invoke_churn_flow": "invoke_churn_flow",
    }
)

workflow.add_edge("invoke_service_flow", END)
workflow.add_edge("invoke_churn_flow", END)

master_app = workflow.compile()