from fastapi import FastAPI, HTTPException
import uvicorn
from pydantic import BaseModel

app = FastAPI(
    title="Mock Customer API",
    description="API Falsa para simular um banco de dados de clientes.",
    version="2.0.0"
)

# --- MODELOS DE DADOS ---
class CustomerIdentification(BaseModel):
    cpf: str

# --- BANCO DE DADOS FALSO ---
MOCK_CUSTOMER_DB = {
    "111.222.333-44": {
        "userID": "user-001",
        "userName": "João Silva",
        "userDocument": "111.222.333-44",
        "plan_value": 139.99, # <-- CAMPO ADICIONADO
        "lstUserPlan": [
            {"planCategory": "I", "planDescription": "Fibra Home 1G"},
        ]
    },
    "555.666.777-88": {
        "userID": "user-002",
        "userName": "Maria Oliveira",
        "userDocument": "555.666.777-88",
        "plan_value": 119.99, # <-- CAMPO ADICIONADO
        "lstUserPlan": [
            {"planCategory": "I", "planDescription": "Fibra Gamer 500M"},
            {"planCategory": "T", "planDescription": "TV Light HD"},
        ]
    },
}

# --- ENDPOINTS DA API ---
@app.post("/customer/identify")
def identify_customer(payload: CustomerIdentification):
    """Busca um cliente pelo CPF."""
    print(f"--- MOCK CUSTOMER API: Recebida requisição de identificação para CPF: {payload.cpf} ---")
    customer_data = MOCK_CUSTOMER_DB.get(payload.cpf)
    if customer_data:
        print(f"--- MOCK CUSTOMER API: Cliente encontrado. ---")
        return customer_data
    
    return {"userID": None, "userName": None, "userDocument": None, "lstUserPlan": []}