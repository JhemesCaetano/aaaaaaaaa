# Arquivo: service_flow/server.py

from fastapi import FastAPI, Request
from service_flow.workflow.graph import service_app

app = FastAPI(
    title="Service Flow Microservice",
    version="1.0.0",
    description="Provides a LangGraph workflow for initial customer service.",
)

@app.post("/invoke")
async def invoke_service_workflow(request: Request):
    """
    Endpoint para invocar o workflow de atendimento do LangGraph.
    """
    payload = await request.json()
    input_data = payload.get("input", {})

    # Invoca o grafo com o input recebido
    result = service_app.invoke(input_data)

    # --- CORREÇÃO APLICADA AQUI ---
    # Em vez de retornar o objeto de estado inteiro (result),
    # retornamos apenas a string de resposta do agente.
    return {"output": result.get("response")}