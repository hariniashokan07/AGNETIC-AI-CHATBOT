import streamlit as st

from database import init_db, get_conversations, update_title

from resume_chat import (
    create_new_chat,
    get_chat_messages,
    resume_chat
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Agentic AI Chatbot",
    page_icon="🤖",
    layout="wide"
)


# --------------------------------------------------
# INITIALIZE DATABASE
# --------------------------------------------------

init_db()


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "thread_id" not in st.session_state:
    st.session_state.thread_id = None

if "messages" not in st.session_state:
    st.session_state.messages = []


# --------------------------------------------------
# HELPER FUNCTION
# --------------------------------------------------

def get_message_text(message):
    """
    Convert LangChain message content into normal text.
    """

    content = message.content

    # Normal string
    if isinstance(content, str):
        return content

    # Gemini sometimes returns a list of content blocks
    if isinstance(content, list):

        text_parts = []

        for item in content:

            if isinstance(item, dict):

                if item.get("type") == "text":
                    text_parts.append(
                        item.get("text", "")
                    )

            elif isinstance(item, str):
                text_parts.append(item)

        return "".join(text_parts)

    return str(content)


# --------------------------------------------------
# CREATE NEW CHAT
# --------------------------------------------------

def start_new_chat():

    thread_id = create_new_chat()

    st.session_state.thread_id = thread_id
    st.session_state.messages = []

    st.rerun()


# --------------------------------------------------
# LOAD PREVIOUS CHAT
# --------------------------------------------------

def load_chat(thread_id):

    messages = get_chat_messages(thread_id)

    st.session_state.thread_id = thread_id
    st.session_state.messages = messages

    st.rerun()


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.title("🤖 AI Chatbot")

    st.caption("Powered by LangGraph + Gemini")

    st.divider()

    # New Chat button
    if st.button(
        "➕ New Chat",
        use_container_width=True
    ):
        start_new_chat()

    st.divider()

    st.subheader("💬 Chat History")

    conversations = get_conversations()

    if conversations:

        for conversation in conversations:

            thread_id = conversation[0]
            title = conversation[1]

            # If title is empty
            if not title:
                title = "New Chat"

            # Limit very long titles
            display_title = title[:35]

            if st.button(
    display_title,
    key=f"chat_{thread_id}",
    use_container_width=True
):load_chat(thread_id)

    else:

        st.info("No previous chats")


# --------------------------------------------------
# MAIN AREA
# --------------------------------------------------

st.title("🤖 Agentic AI Chatbot")

st.caption(
    "Powered by LangGraph + Gemini"
)


# --------------------------------------------------
# WELCOME SCREEN
# --------------------------------------------------

if not st.session_state.messages:

    st.markdown(
        """
        ### 👋 Hello!

        I am your AI assistant.

        Ask me anything below.
        """
    )


# --------------------------------------------------
# DISPLAY PREVIOUS MESSAGES
# --------------------------------------------------

for message in st.session_state.messages:


    message_text = get_message_text(message)


    #hide empty internal tool messages
    if not message_text.strip():
        continue

    # User message
    if message.type == "human":

        with st.chat_message("user"):

            st.write(
                get_message_text(message)
            )

    # AI message
    elif message.type == "ai":

        with st.chat_message("assistant"):

            st.write(
                get_message_text(message)
            )


# --------------------------------------------------
# CHAT INPUT
# --------------------------------------------------

user_input = st.chat_input(
    "Type your message here..."
)


# --------------------------------------------------
# PROCESS USER MESSAGE
# --------------------------------------------------

if user_input:

    # ----------------------------------------------
    # Create conversation automatically
    # ----------------------------------------------

    if st.session_state.thread_id is None:

        thread_id = create_new_chat()

        st.session_state.thread_id = thread_id

    else:

        thread_id = st.session_state.thread_id


    # ----------------------------------------------
    # Display user message immediately
    # ----------------------------------------------

    with st.chat_message("user"):

        st.write(user_input)


    # ----------------------------------------------
    # Get AI response
    # ----------------------------------------------

    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            try:

                response = resume_chat(
                    user_input,
                    thread_id
                )

                st.write(response)

            except Exception as e:

                st.error(
                    f"Error: {e}"
                )

                st.stop()


    # ----------------------------------------------
    # Update chat title
    # ----------------------------------------------

    conversations = get_conversations()

    current_title = None

    for conversation in conversations:

        if conversation[0] == thread_id:

            current_title = conversation[1]

            break


    # Give the conversation a title
    if (
        not current_title
        or current_title == "New Chat"
    ):

        title = user_input[:40]

        update_title(
            thread_id,
            title
        )


    # ----------------------------------------------
    # Reload the messages from LangGraph memory
    # ----------------------------------------------

    st.session_state.messages = get_chat_messages(
        thread_id
    )

    st.rerun()