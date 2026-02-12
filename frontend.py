import streamlit as st
import requests
import json

BACKEND_URL = "http://localhost:8000"


def get_models():
    try:
        response = requests.get(f"{BACKEND_URL}/models", timeout=30)
        if response.status_code == 200:
            data = response.json()
            return [model["id"] for model in data.get("data", [])]
        return []
    except:
        return []


def send_message(messages, model):
    try:
        response = requests.post(
            f"{BACKEND_URL}/chat",
            json={"messages": messages, "model": model},
            timeout=60,
        )
        if response.status_code == 200:
            data = response.json()
            return data["choices"][0]["message"]["content"]
        else:
            return f"Error: {response.status_code} - {response.text}"
    except Exception as e:
        return f"Error: {str(e)}"


st.set_page_config(page_title="Chatbot", page_icon="💬")

st.title("💬 Chatbot")
st.markdown("Powered by OpenRouter")

if "messages" not in st.session_state:
    st.session_state.messages = []

if "available_models" not in st.session_state:
    st.session_state.available_models = []

with st.sidebar:
    st.header("Settings")

    if st.button("🔄 Refresh Models"):
        with st.spinner("Loading models..."):
            models = get_models()
            if models:
                st.session_state.available_models = models
                st.success(f"Loaded {len(models)} models")
            else:
                st.error("Failed to load models")

    if st.session_state.available_models:
        selected_model = st.selectbox(
            "Select Model",
            st.session_state.available_models,
            index=0
            if "arcee-ai/trinity-large-preview:free"
            not in st.session_state.available_models
            else st.session_state.available_models.index(
                "arcee-ai/trinity-large-preview:free"
            ),
        )
    else:
        selected_model = st.text_input(
            "Model ID", value="arcee-ai/trinity-large-preview:free"
        )
        st.info("Click 'Refresh Models' to see available options")

    st.markdown("---")
    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Type your message..."):
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = send_message(st.session_state.messages, selected_model)
            st.markdown(response)

    st.session_state.messages.append({"role": "assistant", "content": response})

st.markdown("---")
st.markdown("💡 Make sure the FastAPI backend is running on port 8000")
