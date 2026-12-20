from langchain_core.messages import HumanMessage
from chatbot_backend import graph


def stream_chat(user_input, thread_id):

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    for message_chunk, metadata in graph.stream(
        {
            "messages": [
                HumanMessage(content=user_input)
            ]
        },
        config=config,
        stream_mode="messages"
    ):

        if message_chunk.content:

            content = message_chunk.content

            # Gemini can sometimes return content as a list
            if isinstance(content, list):

                text = ""

                for item in content:

                    if isinstance(item, dict):

                        if "text" in item:
                            text += item["text"]

                    elif isinstance(item, str):

                        text += item

                yield text

            else:

                yield str(content)