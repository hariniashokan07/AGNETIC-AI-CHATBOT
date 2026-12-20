from uuid import uuid4

from chatbot_backend import graph, memory
from database import create_conversation


# ------------------------------------------
# CREATE NEW CHAT
# ------------------------------------------

def create_new_chat():

    thread_id = str(uuid4())

    create_conversation(
        thread_id,
        "New Chat"
    )

    return thread_id


# ------------------------------------------
# GET ALL PREVIOUS CHATS
# ------------------------------------------

def get_all_chats():

    chat_list = []
    seen_threads = set()

    for checkpoint in memory.list(None):

        config = checkpoint.config

        thread_id = config["configurable"].get(
            "thread_id"
        )

        if (
            thread_id
            and thread_id not in seen_threads
        ):

            seen_threads.add(thread_id)

            chat_list.append(thread_id)

    return chat_list


# ------------------------------------------
# GET CHAT MESSAGES
# ------------------------------------------

def get_chat_messages(thread_id):

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    state = graph.get_state(config)

    if state.values:

        return state.values.get(
            "messages",
            []
        )

    return []


# ------------------------------------------
# RESUME CHAT
# ------------------------------------------

def resume_chat(user_input, thread_id):

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    result = graph.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": user_input
                }
            ]
        },
        config=config
    )

    return result["messages"][-1].content