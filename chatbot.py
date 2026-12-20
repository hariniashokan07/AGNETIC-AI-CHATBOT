from dotenv import load_dotenv
import sqlite3

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage

from langgraph.graph import StateGraph, START, END, MessagesState
from langgraph.checkpoint.sqlite import SqliteSaver


# Load environment variables
load_dotenv()


# Gemini model
llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0
)


# Chatbot node
def chatbot(state: MessagesState):

    response = llm.invoke(state["messages"])

    return {"messages": [response]}


# Create LangGraph
builder = StateGraph(MessagesState)

builder.add_node("chatbot", chatbot)

builder.add_edge(START, "chatbot")
builder.add_edge("chatbot", END)

conn = sqlite3.connect(
    "chatbot.db",
    check_same_thread=False
)

memory = SqliteSaver(conn)

graph = builder.compile(checkpointer=memory)

# Chat menu
print("===================================")
print("      LANGGRAPH GEMINI CHATBOT")
print("===================================")
print()

print("1. New Chat")
print("2. Resume Chat")

choice = input("Choose an option (1/2): ")


# Choose thread
if choice == "1":

    thread_id = input("Enter a new Thread ID: ")

elif choice == "2":

    thread_id = input("Enter the Thread ID to resume: ")

else:

    print("Invalid choice.")
    exit()


# Thread configuration
config = {
    "configurable": {
        "thread_id": thread_id
    }
}


print()
print("Thread ID:", thread_id)
print("Type 'exit' to stop the chatbot.")
print()


# Continuous chat
while True:

    question = input("You: ")

    if question.lower() == "exit":

        print("\nChatbot: Goodbye! 👋")

        break


    # Convert user input into HumanMessage
    user_message = HumanMessage(content=question)


    # Streaming response
    print("Chatbot: ", end="", flush=True)


    for message, metadata in graph.stream(
        {"messages": [user_message]},
        config,
        stream_mode="messages"
    ):

        if message.type == "AIMessageChunk":

            if message.text:

                print(
                    message.text,
                    end="",
                    flush=True
                )


    print("\n")