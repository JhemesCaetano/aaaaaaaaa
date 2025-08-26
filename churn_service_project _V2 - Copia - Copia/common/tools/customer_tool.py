# Arquivo: common/tools/customer_tool.py

import requests
import os
import re
from common.session_data_tool import set_session_data

CUSTOMER_API_URL = os.getenv("CUSTOMER_API_URL", "http://localhost:9001")

def identify_customer(cpf: str, session_id: str) -> dict:
    """
    Executa uma chamada de API para o serviço de clientes para validar e buscar
    os dados do cliente usando o CPF, limpando a formatação do número antes.
    """
    cleaned_cpf = re.sub(r'\D', '', cpf)
    
    print(f"--- Ferramenta: Chamando API para identificar cliente com CPF limpo '{cleaned_cpf}' ---")
    api_url = f"{CUSTOMER_API_URL}/customer/identify"
    payload = {"cpf": cleaned_cpf}
    
    try:
        response = requests.post(api_url, json=payload)
        response.raise_for_status()
        customer_data = response.json()
        
        if customer_data.get("userID"):
            set_session_data(session_id, {"customer_details": customer_data})
        
        return customer_data

    except requests.exceptions.RequestException as e:
        print(f"ERRO na ferramenta identify_customer: {e}")
        return {"error": "Ocorreu um erro ao comunicar com o sistema de clientes."}