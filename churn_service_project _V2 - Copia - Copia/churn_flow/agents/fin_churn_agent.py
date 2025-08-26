"""
FinChurnAgent - responsável pela retenção financeira com fluxo de múltiplas ofertas.
"""
from langchain.agents import AgentExecutor, Tool
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain.agents.format_scratchpad.openai_tools import (
    format_to_openai_tool_messages,
)
from langchain.agents.output_parsers.openai_tools import OpenAIToolsAgentOutputParser
from common.memory import build_memory
from common.prompt_loader import load_prompt
from common.session_data_tool import set_session_data
from churn_flow.tools.offers_tool import get_retention_offers
from churn_flow.config import OPENAI_API_KEY

def build_fin_churn_agent(session_id: str, verbose: bool = True):

    def update_negotiation_state(state_name: str) -> str:
        """Atualiza o estado da negociação no Redis."""
        set_session_data(session_id=session_id, data={"negotiation_state": state_name})
        return f"Estado da negociação atualizado para '{state_name}'. Prossiga com o fluxo."

    def transfer_to_human(*args, **kwargs) -> str:
        """Simula a transferência para um atendente humano."""
        return "Transferência para um especialista humano solicitada. Formule a mensagem final de transferência para o cliente."
    
    def reset_context(*args, **kwargs) -> str:
        """Reseta o contexto e o motivo no Redis."""
        set_session_data(session_id=session_id, data={"context": None, "reason": None, "negotiation_state": None})
        return "Contexto resetado. Formule a mensagem informando o cliente que ele será redirecionado."

    tools = [
        Tool(
            name="update_negotiation_state",
            func=update_negotiation_state,
            description="Use para atualizar o estado da negociação (ex: 'initial', 'offer1_presented')."
        ),
        Tool(
            name="transfer_to_human",
            func=transfer_to_human,
            description="Use quando todas as ofertas forem recusadas para transferir a um especialista."
        ),
        Tool(
            name="reset_context",
            func=reset_context,
            description="Use para resetar a conversa se o cliente fugir do tópico."
        ),
        Tool(
            name="BuscarPlanosEDescontos",
            # --- CORREÇÃO APLICADA AQUI ---
            # A lambda agora aceita quaisquer argumentos (*args, **kwargs) e os ignora,
            # prevenindo o TypeError.
            func=lambda *args, **kwargs: get_retention_offers(session_id),
            description="Use esta ferramenta no início da sua interação para buscar o plano atual do cliente e todas as ofertas de retenção disponíveis antes de começar a negociar."
        )
    ]

    prompt_str = load_prompt("churn_flow/prompts/fin_churn_agent.md")
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", prompt_str),
        ("user", "{input}"),
        ("ai", "{agent_scratchpad}"),
    ])

    llm = ChatOpenAI(model="gpt-4o", temperature=0, openai_api_key=OPENAI_API_KEY)
    llm_with_tools = llm.bind_tools(tools)

    agent_chain = ({
        "input": lambda x: x["input"],
        "agent_scratchpad": lambda x: format_to_openai_tool_messages(x["intermediate_steps"]),
    } | prompt | llm_with_tools | OpenAIToolsAgentOutputParser())

    memory = build_memory(f"{session_id}:fin_churn")
    
    agent_executor = AgentExecutor(
        agent=agent_chain, 
        tools=tools, 
        verbose=verbose, 
        memory=memory,
        handle_parsing_errors=True,
        max_iterations=10
    )

    return agent_executor