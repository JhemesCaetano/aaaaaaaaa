import requests
import os
from common.session_data_tool import get_session_data

OFFERS_API_URL = os.getenv("OFFERS_API_URL", "http://localhost:9000")

def get_retention_offers(session_id: str) -> dict:
    """
    Busca as ofertas de retenção disponíveis, construindo o payload correto para a API de ofertas.
    """
    print(f"--- Ferramenta: Buscando ofertas para a sessão {session_id} ---")
    
    session_data = get_session_data(session_id)
    customer_details = session_data.get("customer_details")

    if not customer_details or not customer_details.get("lstUserPlan"):
        return {"error": "Dados do cliente ou plano não encontrados na sessão."}
        
    api_url = f"{OFFERS_API_URL}/offers/{session_id}"
    
    try:
        # --- CORREÇÃO APLICADA AQUI ---
        # Garantimos que 'plan_value' seja um float antes de enviar.
        # Se 'plan_value' não existir ou for inválido, o bloco 'except' tratará o erro.
        plan_value = float(customer_details.get("plan_value"))

        payload_to_send = {
            "name": customer_details.get("userName"),
            "plan": customer_details["lstUserPlan"][0].get("planDescription"),
            "plan_value": plan_value
        }

        response = requests.post(api_url, json=payload_to_send)
        response.raise_for_status()
        offers_data = response.json()
        
        return {
            "plano_atual": payload_to_send["plan"],
            "valor_atual": payload_to_send["plan_value"],
            "ofertas_disponiveis": offers_data.get("ofertas", [])
        }
        
    except (requests.exceptions.RequestException, KeyError, IndexError, TypeError, ValueError) as e:
        print(f"ERRO na ferramenta get_retention_offers ao montar ou enviar payload: {e}")
        return {"error": f"Ocorreu um erro ao buscar as ofertas disponíveis."}