import requests
import json

# URL do serviço principal que está rodando no Docker
API_URL = "http://localhost:8080/chat"

def enviar_mensagem(session_id: str, mensagem: str):
    """
    Envia uma mensagem para o chatbot e imprime a resposta do agente.
    """
    payload = {"session_id": session_id, "mensagem": mensagem}
    
    print("\n>>>> AGUARDANDO RESPOSTA DO AGENTE...")
    
    try:
        response = requests.post(API_URL, json=payload)
        response.raise_for_status()  # Lança um erro para status HTTP 4xx/5xx
        
        resposta_json = response.json()
        print("\n<<<< RESPOSTA RECEBIDA:")

        # Extrai a resposta do agente do payload
        agent_response = resposta_json.get("resposta", {})
        
        if agent_response:
            agent_name = agent_response.get('agente', 'Agente Desconhecido')
            agent_output = agent_response.get('output', 'Sem mensagem de saída.')
            
            print(f"\n  -> {agent_name}: \"{agent_output}\"\n")
            print("--------------------------------------------------")
            print("(Contexto atual no Redis:)")
            print(json.dumps(agent_response, indent=2, ensure_ascii=False))
            print("--------------------------------------------------")

        else:
            print("\n  -> A resposta não continha um output de agente válido.")
            print(json.dumps(resposta_json, indent=2, ensure_ascii=False))


    except requests.exceptions.RequestException as e:
        print(f"\n!!!! ERRO: Não foi possível conectar à API em {API_URL}.")
        print(f"!!!! Detalhes: {e}")
    except json.JSONDecodeError:
        print("\n!!!! ERRO: A resposta da API não era um JSON válido.")
        print(f"!!!! Resposta recebida: {response.text}")

if __name__ == "__main__":
    print("===================================================================")
    print("========= INICIANDO SIMULADOR DE CHAT VIA TERMINAL =========")
    print("===================================================================")
    
    # Define um ID de sessão fixo para facilitar os testes
    session_id = "conversa-terminal-001"
    print(f"\nIniciando chat com a sessão: '{session_id}'.")
    print("Digite 'sair' a qualquer momento para terminar.")
    print("-------------------------------------------------------------------\n")

    while True:
        mensagem_cliente = input("VOCÊ: ")
        if mensagem_cliente.lower() in ["sair", "exit", "quit"]:
            print("\nEncerrando o simulador de chat.")
            break
        if not mensagem_cliente:
            continue
            
        enviar_mensagem(session_id, mensagem_cliente)