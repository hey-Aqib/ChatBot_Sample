"""LangGraph multi-agent: Router -> (Order Agent | Policy Agent) -> END
Memory: MemorySaver checkpointer (thread_id ke hisab se chat history yaad rakhta hai).
"""
from typing import Annotated, Literal

from langchain.agents import create_agent
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from typing_extensions import TypedDict

from tools import order_tools, policy_tools

# Groq model (GROQ_API_KEY .env se khud utha leta hai). Tool calling support wala model chahiye.
llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)


class State(TypedDict):
    messages: Annotated[list, add_messages]  # poori conversation (memory)
    route: str


# ---- Agent 1: Order Agent (tools: order status, return request) ----
order_agent = create_agent(
    llm,
    tools=order_tools,
    system_prompt=(
        "You are the Order Support agent of ShopEasy. Use tools to check orders or "
        "create returns. Ask for the order ID if missing. Reply in the user's language "
        "(Urdu/Roman Urdu/English), short and friendly."
    ),
)

# ---- Agent 2: Policy Agent (RAG tool) ----
policy_agent = create_agent(
    llm,
    tools=policy_tools,
    system_prompt=(
        "You are the Policy Support agent of ShopEasy. ALWAYS call search_store_policies "
        "and answer only from its result. If answer is not there, say you don't know. "
        "Reply in the user's language, short and friendly."
    ),
)


# ---- Router node: user ka sawal kis agent ko jaye? ----
def router(state: State) -> dict:
    prompt = (
        "Classify the customer's latest message. Reply with exactly one word:\n"
        "'order' -> about an order, tracking, return request for a specific order\n"
        "'policy' -> about policies, shipping, refund, payment, warranty, general info"
    )
    result = llm.invoke([SystemMessage(content=prompt)] + state["messages"][-4:])
    route = "order" if "order" in result.content.lower() else "policy"
    return {"route": route}


def pick_agent(state: State) -> Literal["order_agent", "policy_agent"]:
    return "order_agent" if state["route"] == "order" else "policy_agent"


def run_order(state: State) -> dict:
    out = order_agent.invoke({"messages": state["messages"]})
    return {"messages": [out["messages"][-1]]}


def run_policy(state: State) -> dict:
    out = policy_agent.invoke({"messages": state["messages"]})
    return {"messages": [out["messages"][-1]]}


builder = StateGraph(State)
builder.add_node("router", router)
builder.add_node("order_agent", run_order)
builder.add_node("policy_agent", run_policy)
builder.add_edge(START, "router")
builder.add_conditional_edges("router", pick_agent)
builder.add_edge("order_agent", END)
builder.add_edge("policy_agent", END)

graph = builder.compile(checkpointer=MemorySaver())


def chat(message: str, thread_id: str) -> tuple[str, str]:
    config = {"configurable": {"thread_id": thread_id}, "run_name": "support-chat"}
    result = graph.invoke({"messages": [HumanMessage(content=message)]}, config)
    return result["messages"][-1].content, result["route"]
