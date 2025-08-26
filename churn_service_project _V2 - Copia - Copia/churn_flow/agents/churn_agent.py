"""
ChurnAgent - responsável por identificar o motivo do cancelamento.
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
# --- IMPORTAÇÃO CORRIGIDA ---
from common.tools.customer_tool import identify_customer 
from churn_flow.config import OPENAI_API_KEY

def build_churn_agent(session_id: str, verbose: bool = True):

    def set_reason_and_confirm(reason_name: str) -> str:
        """Invoca a ferramenta para definir o motivo e retorna uma confirmação para o agente."""
        set_session_data(session_id=session_id, data={"reason": reason_name})
        return f"Motivo definido como '{reason_name}'. Agora, formule sua resposta final para o cliente."

    tools = [
        Tool(
            name="set_session_data",
            func=set_reason_and_confirm,
            description="Use esta ferramenta para definir o motivo (reason) do cancelamento."
        ),
        Tool(
            name="IdentificarCliente",
            func=lambda cpf: identify_customer(cpf=cpf, session_id=session_id),
            description="Use esta ferramenta para validar e buscar os dados de um cliente usando o CPF, caso ele ainda não tenha sido identificado."
        )
    ]

    prompt_str = load_prompt("churn_flow/prompts/churn_agent.md")
    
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

    memory = build_memory(f"{session_id}:churn")
    
    agent_executor = AgentExecutor(
        agent=agent_chain, 
        tools=tools, 
        verbose=verbose, 
        memory=memory,
        handle_parsing_errors=True,
        max_iterations=10
    )

    return agent_executor