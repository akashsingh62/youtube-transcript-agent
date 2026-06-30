# import os
# from rag.qa_chain import ask_question
# from graph.workflow import graph
# from langgraph.prebuilt import create_react_agent





# def save_transcript(video_id, transcript):

#     os.makedirs(
#         "outputs/transcripts",
#         exist_ok=True
#     )

#     path = f"outputs/transcripts/{video_id}.txt"

#     with open(
#         path,
#         "w",
#         encoding="utf-8"
#     ) as f:
#         f.write(transcript)


# def save_summary(video_id, summary):

#     os.makedirs(
#         "outputs/summaries",
#         exist_ok=True
#     )

#     path = f"outputs/summaries/{video_id}.txt"

#     with open(
#         path,
#         "w",
#         encoding="utf-8"
#     ) as f:
#         f.write(summary)


# if __name__ == "__main__":

#     url = input(
#         "\nEnter YouTube URL: "
#     )

#     result = graph.invoke(
#         {
#             "video_url": url
#         }
#     )
# ### adding chat loop into it .
# print("\n")
# print("=" * 60)
# print("VIDEO ID")
# print("=" * 60)

# print(result["video_id"])

# print("\n")
# print("=" * 60)
# print("SUMMARY")
# print("=" * 60)

# print(result["summary"])

# save_transcript(
#     result["video_id"],
#     result["transcript"]
# )

# save_summary(
#     result["video_id"],
#     result["summary"]
# )

# print(
#     "\nTranscript and Summary saved successfully."
# )

# vectorstore = result["vectorstore"]

# while True:

#     question = input(
#         "\nAsk Question (or type exit): "
#     )

#     if question.lower() == "exit":
#         break

#     answer = ask_question(
#         vectorstore,
#         question
#     )

#     print("\nAI:")
#     print(answer)


















"""
Streamlit frontend for the YouTube Learning Assistant Agent.

This version provides a cleaner landing experience with a top navigation
menu, quick actions, download center, and a history-aware chat panel.
"""

import io
import os
import time
import json
from typing import Any, Dict, List

import streamlit as st
from streamlit.components.v1 import html as st_html

from graph.workflow import graph
from agent.react_agent import agent
from tools import rag_tool


# ---------------------------
# Helper: file writers
# ---------------------------
def save_transcript(video_id: str, transcript: str) -> str:
    os.makedirs("outputs/transcripts", exist_ok=True)
    path = f"outputs/transcripts/{video_id}.txt"
    with open(path, "w", encoding="utf-8") as f:
        f.write(transcript)
    return path


def save_summary(video_id: str, summary: str) -> str:
    os.makedirs("outputs/summaries", exist_ok=True)
    path = f"outputs/summaries/{video_id}.txt"
    with open(path, "w", encoding="utf-8") as f:
        f.write(summary)
    return path


# ---------------------------
# Streamlit UI helpers
# ---------------------------
def safe_toast(msg: str):
    try:
        st.toast(msg)
    except Exception:
        st.info(msg)


def copy_button(text: str, key: str = "copy"):
    """Render a small copy-to-clipboard button using HTML/JS safely."""
    safe_js_str = json.dumps(text)
    btn_id = f"cpy-{key}"
    js = f"""
    <button id="{btn_id}">Copy</button>
    <script>
    document.getElementById('{btn_id}').addEventListener('click', () => {{
        navigator.clipboard.writeText({safe_js_str});
    }});
    </script>
    """
    st_html(js, height=40)


def init_state():
    """Initialize Streamlit session state keys used by the app."""
    if "video_id" not in st.session_state:
        st.session_state.video_id = None
    if "transcript" not in st.session_state:
        st.session_state.transcript = None
    if "summary" not in st.session_state:
        st.session_state.summary = None
    if "vectorstore" not in st.session_state:
        st.session_state.vectorstore = None
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "status_messages" not in st.session_state:
        st.session_state.status_messages = []
    if "menu_view" not in st.session_state:
        st.session_state.menu_view = "Overview"


def add_status(msg: str):
    st.session_state.status_messages.append(f"{time.strftime('%H:%M:%S')} - {msg}")


def clear_chat():
    st.session_state.chat_history = []
    safe_toast("Chat cleared")


def append_chat_message(role: str, content: str, label: str | None = None, message_type: str = "chat"):
    entry: Dict[str, Any] = {"role": role, "content": content, "type": message_type}
    if label:
        entry["label"] = label
    st.session_state.chat_history.append(entry)


# ---------------------------
# Core: process YouTube URL
# ---------------------------
def process_video(url: str):
    """Invoke the existing LangGraph workflow to process video and populate session state."""
    add_status("Starting video processing")
    with st.spinner("Processing video with LangGraph workflow..."):
        try:
            result = graph.invoke({"video_url": url})
        except Exception as e:
            add_status(f"Workflow error: {e}")
            safe_toast(f"Processing failed: {e}")
            return None

    st.session_state.video_id = result.get("video_id")
    st.session_state.transcript = result.get("transcript")
    st.session_state.summary = result.get("summary")
    st.session_state.vectorstore = result.get("vectorstore")

    try:
        save_transcript(st.session_state.video_id, st.session_state.transcript)
        save_summary(st.session_state.video_id, st.session_state.summary)
        add_status("Saved transcript and summary to outputs/")
    except Exception as e:
        add_status(f"Save error: {e}")

    try:
        rag_tool.VECTORSTORE = st.session_state.vectorstore
        add_status("Vectorstore attached to RAG tool")
    except Exception as e:
        add_status(f"Vectorstore attach error: {e}")

    st.session_state.chat_history = []
    safe_toast("Video processed successfully")
    return result


# ---------------------------
# Core: Agent chat interaction
# ---------------------------
def agent_chat(user_message: str) -> str:
    """Send a message to the ReAct agent and return the assistant response."""
    add_status("Agent invoked")
    try:
        response = agent.invoke({"messages": [("user", user_message)]})
        content = None
        if isinstance(response, dict) and "messages" in response:
            msgs = response["messages"]
            if len(msgs) > 0:
                last = msgs[-1]
                content = getattr(last, "content", None) or (last if isinstance(last, str) else str(last))
        if content is None:
            content = str(response)
        add_status("Agent responded")
        return content
    except Exception as e:
        add_status(f"Agent error: {e}")
        return f"Error: {e}"


def run_quick_action(label: str, prompt: str):
    if not st.session_state.video_id:
        safe_toast("Please process a YouTube video first.")
        return

    append_chat_message("user", prompt, label=label, message_type="quick_action")
    with st.spinner(f"{label} is being generated..."):
        answer = agent_chat(prompt)
    append_chat_message("assistant", answer, label=label, message_type="quick_action")
    st.session_state.menu_view = "Chat History"
    safe_toast(f"{label} added to history")


# ---------------------------
# UI: render chat messages
# ---------------------------
def render_chat_history():
    if not st.session_state.chat_history:
        st.info("No chat yet. Ask a question about the video to start the conversation.")
        return

    for msg in st.session_state.chat_history:
        role = msg.get("role")
        content = msg.get("content")
        label = msg.get("label") or ("You" if role == "user" else "Assistant")

        if role == "user":
            st.markdown(
                f"<div style='padding:12px 14px; border-radius:12px; background:#1d4ed8; color:white; margin:8px 0;'>"
                f"<strong>You</strong><br>{content}</div>",
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f"<div style='padding:12px 14px; border-radius:12px; background:#e5e7eb; color:#111827; margin:8px 0;'>"
                f"<strong>Assistant</strong><br>{content}</div>",
                unsafe_allow_html=True,
            )


# ---------------------------
# UI: navigation menu
# ---------------------------
def render_navbar():
    st.markdown(
        """
        <style>
        .nav-pill {
            background: #111827;
            color: white;
            padding: 10px 14px;
            border-radius: 999px;
            text-align: center;
            font-weight: 600;
            margin-bottom: 8px;
        }
        .nav-pill:hover {
            background: #1f2937;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    menu_items = ["Overview", "Quick Actions", "Download Center", "Chat History"]
    cols = st.columns(len(menu_items))
    for col, item in zip(cols, menu_items):
        active = st.session_state.menu_view == item
        with col:
            if st.button(item, key=f"nav_{item}", use_container_width=True, type="primary" if active else "secondary"):
                st.session_state.menu_view = item


# ---------------------------
# UI: overview page
# ---------------------------
def render_overview():
    st.subheader("Paste a YouTube URL")
    col1, col2 = st.columns([7, 3], gap="small")
    with col1:
        url = st.text_input("", value="", placeholder="https://www.youtube.com/watch?v=...", label_visibility="collapsed")
    with col2:
        process_clicked = st.button("Process video", use_container_width=True)

    if process_clicked and url:
        process_video(url)

    if st.session_state.summary:
        st.markdown("---")
        st.subheader("Summary")
        st.markdown(
            """
            <div style='padding:16px; border-radius:12px; background:#f8fafc; border:1px solid #e2e8f0;'>
            """,
            unsafe_allow_html=True,
        )
        st.write(st.session_state.summary[:1200])
        st.markdown("</div>", unsafe_allow_html=True)
        with st.expander("Open full summary"):
            st.write(st.session_state.summary)
            copy_button(st.session_state.summary, key="summary_copy")
    else:
        st.info("Process a YouTube video to reveal the summary and unlock transcript-based chat.")

    st.markdown("---")
    st.markdown(
        """
        <div style='padding:14px 16px; border-radius:12px; background:#0f172a; color:white; margin-bottom:12px;'>
        <strong>RAG Chat</strong>
        </div>
        """,
        unsafe_allow_html=True,
    )

    try:
        user_input = st.chat_input("Ask about the video or general questions...")
    except Exception:
        user_input = st.text_input("Ask about the video or general questions...")

    if user_input:
        append_chat_message("user", user_input, message_type="chat")
        with st.spinner("Agent is thinking..."):
            answer = agent_chat(user_input)
        append_chat_message("assistant", answer, message_type="chat")

    render_chat_history()


# ---------------------------
# UI: quick actions page
# ---------------------------
def render_quick_actions():
    st.subheader("Quick Actions")
    st.caption("Generate study materials and save them into your chat history.")

    actions = [
        ("Summarize this video", "Summarize the video transcript concisely."),
        ("Generate notes", "Create structured study notes from the transcript."),
        ("Generate quiz", "Create a short quiz with 5 questions based on the transcript."),
        ("Interview questions", "Create interview questions and answers for the topic covered."),
    ]

    cols = st.columns(2)
    for idx, (label, prompt) in enumerate(actions):
        with cols[idx % 2]:
            if st.button(label, use_container_width=True):
                run_quick_action(label, prompt)


# ---------------------------
# UI: download center page
# ---------------------------
def render_download_center():
    st.subheader("Download Center")
    st.caption("Download the latest transcript, summary, notes, or quiz from your current session.")

    if st.session_state.transcript:
        b = io.BytesIO(st.session_state.transcript.encode("utf-8"))
        st.download_button(
            "Download transcript",
            b,
            file_name=f"{st.session_state.video_id or 'video'}_transcript.txt",
            use_container_width=True,
        )

    if st.session_state.summary:
        b = io.BytesIO(st.session_state.summary.encode("utf-8"))
        st.download_button(
            "Download summary",
            b,
            file_name=f"{st.session_state.video_id or 'video'}_summary.txt",
            use_container_width=True,
        )

    notes = next((msg["content"] for msg in reversed(st.session_state.chat_history) if msg.get("role") == "assistant" and "note" in msg["content"].lower()), None)
    if notes:
        b = io.BytesIO(notes.encode("utf-8"))
        st.download_button("Download notes", b, file_name=f"{st.session_state.video_id or 'video'}_notes.txt", use_container_width=True)

    quiz = next((msg["content"] for msg in reversed(st.session_state.chat_history) if msg.get("role") == "assistant" and "quiz" in msg["content"].lower()), None)
    if quiz:
        b = io.BytesIO(quiz.encode("utf-8"))
        st.download_button("Download quiz", b, file_name=f"{st.session_state.video_id or 'video'}_quiz.txt", use_container_width=True)

    if not st.session_state.transcript and not st.session_state.summary:
        st.info("Process a video first to enable downloads.")


# ---------------------------
# UI: chat history page
# ---------------------------
def render_chat_history_page():
    st.subheader("Chat History")
    st.caption("Review everything generated for the current session.")

    if not st.session_state.chat_history:
        st.info("No history yet. Process a video, ask a question, or run a quick action.")
        return

    for entry in st.session_state.chat_history:
        label = entry.get("label", entry.get("type", "message")).title()
        with st.container():
            st.markdown(
                f"<div style='padding:12px 14px; border-radius:10px; background:#f8fafc; color:#111827; border:1px solid #cbd5e1; margin-bottom:10px;'>"
                f"<strong>{label}</strong><br>{entry['content']}</div>",
                unsafe_allow_html=True,
            )


# ---------------------------
# UI Layout and Controls
# ---------------------------
def main():
    st.set_page_config(page_title="YouTube Learning Assistant Agent", layout="wide")
    init_state()

    with st.sidebar:
        st.title("YouTube Learning Assistant")
        st.caption("LangGraph • RAG • ReAct Agent")
        st.markdown("---")
        st.write("Turn any YouTube video into a summary, study companion, and downloadable assets.")
        st.markdown("---")
        if st.button("Clear chat history", use_container_width=True):
            clear_chat()

    st.title("YouTube Learning Assistant")
    st.caption("A polished landing flow for summarizing videos and chatting with their transcript.")
    render_navbar()

    if st.session_state.menu_view == "Quick Actions":
        render_quick_actions()
    elif st.session_state.menu_view == "Download Center":
        render_download_center()
    elif st.session_state.menu_view == "Chat History":
        render_chat_history_page()
    else:
        render_overview()


if __name__ == "__main__":
    main()