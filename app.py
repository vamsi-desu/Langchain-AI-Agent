import streamlit as st

from agent import run_agent


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="AI Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# DARK THEME
# ============================================================

st.markdown(
    """
    <style>

    /* Main background */
    .stApp {
        background-color: #212121;
        color: #FFFFFF;
    }

    /* Main content */
    .main .block-container {
        max-width: 900px;
        padding-top: 20px;
        padding-bottom: 100px;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #171717;
    }

    [data-testid="stSidebar"] * {
        color: #FFFFFF;
    }

    /* Sidebar buttons */
    [data-testid="stSidebar"] .stButton button {
        background-color: #2B2B2B;
        color: #FFFFFF;
        border: 1px solid #444444;
        border-radius: 8px;
    }

    [data-testid="stSidebar"] .stButton button:hover {
        background-color: #3A3A3A;
        border-color: #666666;
    }

    /* Chat messages */
    [data-testid="stChatMessage"] {
        border-radius: 12px;
        margin-bottom: 10px;
    }

    /* User message */
    [data-testid="stChatMessage"]:has(
        [data-testid="chatAvatarIcon-user"]
    ) {
        background-color: #2B2B2B;
    }

    /* Assistant message */
    [data-testid="stChatMessage"]:has(
        [data-testid="chatAvatarIcon-assistant"]
    ) {
        background-color: #262626;
    }

    /* Chat text */
    [data-testid="stChatMessage"] p {
        color: #F5F5F5 !important;
    }

    [data-testid="stChatMessage"] li {
        color: #F5F5F5 !important;
    }

    [data-testid="stChatMessage"] strong {
        color: #FFFFFF !important;
    }

    /* Chat input */
    [data-testid="stChatInput"] > div {
        background-color: #2B2B2B !important;
        border: 1px solid #555555 !important;
        border-radius: 16px !important;
    }

    [data-testid="stChatInput"] textarea {
        background-color: #2B2B2B !important;
        color: #FFFFFF !important;
    }

    [data-testid="stChatInput"] textarea::placeholder {
        color: #999999 !important;
    }

    /* Horizontal line */
    hr {
        border-color: #3A3A3A !important;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# SESSION STATE
# ============================================================

if "messages" not in st.session_state:
    st.session_state.messages = []


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.title("🤖 AI Agent")

    st.markdown("---")

    # New chat
    if st.button(
        "＋  New Chat",
        use_container_width=True,
    ):
        st.session_state.messages = []
        st.rerun()

    st.markdown("### Tools")

    st.write("🔎 Employee RAG")
    st.write("🐙 GitHub")
    st.write("✉️ Gmail")
    st.write("🛡️ Guardrails")

    # Conversation history
    if st.session_state.messages:

        st.markdown("### Recent Questions")

        questions = [
            message["content"]
            for message in st.session_state.messages
            if message["role"] == "user"
        ]

        for index, question in enumerate(
            questions[-10:],
            start=1,
        ):

            question = str(question).replace(
                "\n",
                " ",
            )

            if len(question) > 35:
                question = question[:35] + "..."

            st.caption(
                f"{index}. {question}"
            )

    st.markdown("---")

    # Clear chat
    if st.button(
        "🗑️ Clear Chat",
        use_container_width=True,
    ):
        st.session_state.messages = []
        st.rerun()


# ============================================================
# MAIN TITLE
# ============================================================

st.title("🤖 AI Agent")

st.caption(
    "LangChain • RAG • GitHub • Gmail • Guardrails"
)


# ============================================================
# WELCOME SCREEN
# ============================================================

if not st.session_state.messages:

    st.markdown(
        "<br><br><br>",
        unsafe_allow_html=True,
    )

    st.markdown(
        "## How can I help you?"
    )

    st.caption(
        "Ask about employees, GitHub repositories, or Gmail."
    )


# ============================================================
# DISPLAY CHAT HISTORY
# ============================================================

for message in st.session_state.messages:

    if message["role"] == "user":

        with st.chat_message(
            "user",
            avatar="👤",
        ):

            st.markdown(
                message["content"]
            )

    else:

        with st.chat_message(
            "assistant",
            avatar="🤖",
        ):

            st.markdown(
                message["content"]
            )


# ============================================================
# CHAT INPUT
# ============================================================

user_input = st.chat_input(
    "Message AI Agent..."
)


# ============================================================
# PROCESS USER INPUT
# ============================================================

if user_input:

    # --------------------------------------------------------
    # Save user message
    # --------------------------------------------------------

    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_input,
        }
    )


    # --------------------------------------------------------
    # Display user message
    # --------------------------------------------------------

    with st.chat_message(
        "user",
        avatar="👤",
    ):

        st.markdown(
            user_input
        )


    # --------------------------------------------------------
    # Run agent
    # --------------------------------------------------------

    with st.chat_message(
        "assistant",
        avatar="🤖",
    ):

        with st.spinner(
            "Thinking..."
        ):

            try:

                response = run_agent(
                    user_input
                )

                if response is None:
                    response = (
                        "The agent returned no response."
                    )

                response = str(
                    response
                )

            except Exception as error:

                response = (
                    "I couldn't complete the request.\n\n"
                    f"Error: `{error}`"
                )

        st.markdown(
            response
        )


    # --------------------------------------------------------
    # Save assistant response
    # --------------------------------------------------------

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": response,
        }
    )


    # Refresh
    st.rerun()


