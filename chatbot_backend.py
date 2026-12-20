from dotenv import load_dotenv
import sqlite3

from langchain_google_genai import ChatGoogleGenerativeAI

from langgraph.graph import StateGraph, START, END, MessagesState
from langgraph.checkpoint.sqlite import SqliteSaver

from langgraph.prebuilt import ToolNode, tools_condition

from tools import calculator


load_dotenv()


# --------------------------------------------------
# GEMINI
# --------------------------------------------------

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0
)


# --------------------------------------------------
# CONNECT TOOLS TO GEMINI
# --------------------------------------------------

tools = [calculator]

llm_with_tools = llm.bind_tools(tools)


# --------------------------------------------------
# CHATBOT NODE
# --------------------------------------------------

def chatbot(state: MessagesState):

    response = llm_with_tools.invoke(
        state["messages"]
    )

    return {
        "messages": [response]
    }


# --------------------------------------------------
# LANGGRAPH
# --------------------------------------------------

builder = StateGraph(MessagesState)


# Chatbot node
builder.add_node(
    "chatbot",
    chatbot
)


# Tool node
builder.add_node(
    "tools",
    ToolNode(tools)
)


# --------------------------------------------------
# EDGES
# --------------------------------------------------

builder.add_edge(
    START,
    "chatbot"
)


# Decide whether to use a tool
builder.add_conditional_edges(
    "chatbot",
    tools_condition
)


# After tool execution,
# go back to chatbot
builder.add_edge(
    "tools",
    "chatbot"
)


# --------------------------------------------------
# SQLITE DATABASE
# --------------------------------------------------

conn = sqlite3.connect(
    "chatbot.db",
    check_same_thread=False
)


memory = SqliteSaver(conn)


# --------------------------------------------------
# COMPILE GRAPH
# --------------------------------------------------

graph = builder.compile(
    checkpointer=memory
)