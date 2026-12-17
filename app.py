
import streamlit as st

from main import (
    agent,
    STUDENT,
    SCHEDULE,
    config,
    clear_memory
)


# 1. Page Configuration
st.set_page_config(
    page_title="Student Helper AI",
    page_icon="🎓",
    layout="wide"
)


# 2. Custom CSS
st.markdown("""
<style>

    .stApp {
        background-color: #f8fafc;
    }

    [data-testid="stSidebar"] {
        background-color: #eef2ff;
    }

    .stButton button {
        border-radius: 10px;
        font-weight: 600;
    }

    .main-title {
        color: #3730a3;
        font-size: 36px;
        font-weight: 700;
    }

    /* Chat Messages */
    [data-testid="stChatMessage"] {
        border-radius: 16px;
        padding: 15px;
        margin-bottom: 12px;
    }

    /* Fixed Chat Input */
    [data-testid="stChatInput"] {
        position: fixed;
        bottom: 12px;
        left: calc(50% + 115px);
        transform: translateX(-50%);
        width: min(65%, 750px);
        max-width: 750px;
        min-width: 300px;
        z-index: 999;
        background-color: #f8fafc;
        padding: 8px 0;
    }

    /* Chat Input Design */
    [data-testid="stChatInput"] textarea {
        border-radius: 18px;
        padding: 12px;
        font-size: 15px;
    }

    /* Space for Fixed Input */
    .main .block-container {
        max-width: 1100px;
        padding-bottom: 100px;
    }

    /* Mobile Responsive */
    @media (max-width: 768px) {

        [data-testid="stChatInput"] {
            left: 50%;
            width: 90%;
            min-width: 0;
        }

    }

</style>
""", unsafe_allow_html=True)


# 3. Session State
if "messages" not in st.session_state:
    st.session_state.messages = []


# 4. Streaming Function
def stream_agent_response(question):

    for message_chunk, metadata in agent.stream(
        {
            "messages": [
                {
                    "role": "user",
                    "content": question
                }
            ]
        },
        config,
        stream_mode="messages"
    ):

        if metadata.get("langgraph_node") == "model":

            content = message_chunk.content

            if isinstance(content, str) and content:
                yield content

            elif isinstance(content, list):

                for item in content:

                    if isinstance(item, dict) and item.get("type") == "text":

                        text_content = item.get("text", "")

                        if text_content:
                            yield text_content


# 5. Sidebar
with st.sidebar:

    st.title("🎓 Student Helper AI")

    st.success("AI Assistant Ready")

    st.divider()

    st.subheader("👤 Student Profile")

    st.write("**Name:**", STUDENT["name"])
    st.write("**Degree:**", STUDENT["degree"])
    st.write("**University:**", STUDENT["university"])

    st.divider()

    st.subheader("💻 Skills")

    for skill in STUDENT["skills"]:
        st.write(f"• {skill}")

    st.divider()

    st.subheader("🎯 Learning Goals")

    for goal in STUDENT["learning_goals"]:
        st.write(f"• {goal}")

    st.divider()

    st.subheader("📅 Course Schedule")

    for course, timing in SCHEDULE.items():

        st.write(f"**{course.title()}**")
        st.caption(timing)

    st.divider()

    # Clear Chat
    if st.button("🗑️ Clear Chat", use_container_width=True):

        try:

            clear_memory()

            st.session_state.messages = []

            st.rerun()

        except Exception as error:

            st.error(f"Unable to clear conversation: {error}")


# 6. Main Header
st.markdown(
    '<p class="main-title">👋 Hello, Shoaib!</p>',
    unsafe_allow_html=True
)

st.subheader("Your Personal AI Study Assistant")

st.write(
    "Ask anything! Get help with programming, AI, study plans, "
    "course schedules, calculations and software engineering."
)


# 7. Dashboard
col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "My Degree",
        "BS Software Engineering"
    )

with col2:
    st.metric(
        "Total Skills",
        len(STUDENT["skills"])
    )

with col3:
    st.metric(
        "Learning Goals",
        len(STUDENT["learning_goals"])
    )


st.divider()


# 8. AI Chat Section
st.subheader("💬 Chat with Your AI Assistant")


# 9. Display Previous Messages
# Oldest message first, newest message last
for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# 10. User Input at Bottom
question = st.chat_input(
    "Message Student Helper AI..."
)


# 11. Process Question with Live Streaming
if question:

    # Save User Message
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    # Display User Message
    with st.chat_message("user"):
        st.markdown(question)

    try:

        # Live Streaming AI Response
        with st.chat_message("assistant"):

            answer = st.write_stream(
                stream_agent_response(question)
            )

        # Save AI Response
        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })

    except Exception as error:

        st.error(f"Streaming Error: {error}")

        st.session_state.messages.append({
            "role": "assistant",
            "content": "Something went wrong. Please try again."
        })

    # Refresh Chat
    st.rerun()
