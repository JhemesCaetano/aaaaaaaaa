# Arquivo: churn_flow/server.py

from fastapi import FastAPI, Request
from churn_flow.workflow.graph import churn_app

app = FastAPI(
    title="Churn Flow Microservice",
    version="1.0.0",
    description="Provides a LangGraph workflow for handling customer churn.",
)

@app.post("/invoke")
async def invoke_churn_workflow(request: Request):
    """
    Endpoint para invocar o workflow de churn do LangGraph.
    """
    payload = await request.json()
    input_data = payload.get("input", {})

    # Invoca o grafo com o input recebido
    result = churn_app.invoke(input_data)
    
    # --- CORREÇÃO APLICADA AQUI ---
    # Retornamos apenas a string de resposta do agente.
    return {"output": result.get("response")}