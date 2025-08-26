# Arquivo: service_flow/workflow/graph.py

from langgraph.graph import StateGraph, END
from typing import TypedDict, Optional
from service_flow.agents.service_agent import build_service_agent
from common.session_data_tool import get_session_data
import re

class ServiceAgentState(TypedDict):
    session_id: str
    last_message: str
    response: Optional[str]

def clean_json_string(s: str) -> str:
    """Remove a formatação de markdown de uma string JSON."""
    match = re.search(r'```(json)?\s*([\s\S]*?)\s*```', s)
    if match:
        return match.group(2).strip()
    return s.strip()

def service_agent_node(state: ServiceAgentState):
    """Executa o ServiceAgent."""
    print("--- EXECUTANDO NÓ: ServiceAgent (Atendimento Inicial) ---")
    session_data = get_session_data(state["session_id"])
    
    # --- CORREÇÃO APLICADA AQUI ---
    if session_data is None:
        session_data = {}

    agent = build_service_agent(state["session_id"])

    context_msg = f"Dados do cliente: {session_data.get('customer_details', {})}. Mensagem do cliente: {state['last_message']}"
    result = agent.invoke({"input": context_msg})
    
    state["response"] = clean_json_string(result.get("output", "{}"))
    return state

workflow = StateGraph(ServiceAgentState)

workflow.add_node("service_agent", service_agent_node)
workflow.set_entry_point("service_agent")
workflow.add_edge("service_agent", END)

service_app = workflow.compile()