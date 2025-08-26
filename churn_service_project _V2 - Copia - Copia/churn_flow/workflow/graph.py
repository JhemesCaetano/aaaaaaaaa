# Arquivo: churn_flow/workflow/graph.py

from langgraph.graph import StateGraph, END
from typing import TypedDict, Optional

from common.session_data_tool import get_session_data
from churn_flow.agents.churn_agent import build_churn_agent
from churn_flow.agents.fin_churn_agent import build_fin_churn_agent
import re

class ChurnAgentState(TypedDict):
    session_id: str
    last_message: str
    response: Optional[str]

def clean_json_string(s: str) -> str:
    """Remove a formatação de markdown de uma string JSON."""
    match = re.search(r'```(json)?\s*([\s\S]*?)\s*```', s)
    if match:
        return match.group(2).strip()
    return s.strip()

def churn_agent_node(state: ChurnAgentState):
    """Executa o ChurnAgent para identificar o motivo."""
    print("--- EXECUTANDO NÓ: ChurnAgent (Diagnóstico) ---")
    session_data = get_session_data(state["session_id"])

    # --- CORREÇÃO APLICADA AQUI ---
    if session_data is None:
        session_data = {}

    agent = build_churn_agent(state["session_id"])
    
    full_context_input = f"Dados da sessão atual: {session_data}. Última mensagem do cliente: {state['last_message']}"
    result = agent.invoke({"input": full_context_input})
    
    state["response"] = clean_json_string(result.get("output", "{}"))
    return state

def fin_churn_agent_node(state: ChurnAgentState):
    """Executa o FinChurnAgent para negociação."""
    print("--- EXECUTANDO NÓ: FinChurnAgent (Negociação) ---")
    session_data = get_session_data(state["session_id"])

    # --- CORREÇÃO APLICADA AQUI ---
    if session_data is None:
        session_data = {}

    agent = build_fin_churn_agent(state["session_id"])

    full_context_input = f"Dados da sessão atual: {session_data}. Última mensagem do cliente: {state['last_message']}"
    result = agent.invoke({"input": full_context_input})

    state["response"] = clean_json_string(result.get("output", "{}"))
    return state

def route_churn(state: ChurnAgentState):
    """Decide se a negociação financeira começa ou se o motivo ainda precisa ser identificado."""
    session_data = get_session_data(state["session_id"])
    
    # --- CORREÇÃO APLICADA AQUI ---
    if session_data is None:
        session_data = {}

    reason = session_data.get("reason")

    print(f"--- ROTEADOR CHURN: Motivo='{reason}' ---")
    
    if reason == "financeiro":
        return "fin_churn_agent"
    else:
        return "churn_agent"

workflow = StateGraph(ChurnAgentState)

workflow.add_node("churn_agent", churn_agent_node)
workflow.add_node("fin_churn_agent", fin_churn_agent_node)

workflow.set_conditional_entry_point(
    route_churn,
    {
        "churn_agent": "churn_agent",
        "fin_churn_agent": "fin_churn_agent",
    }
)

workflow.add_edge("churn_agent", END)
workflow.add_edge("fin_churn_agent", END)

churn_app = workflow.compile()