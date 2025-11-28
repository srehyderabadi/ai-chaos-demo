import streamlit as st
import os
from backend import chat_with_ollama, chat_with_openai

# Streamlit App Configuration
st.set_page_config(page_title="MCP Client", page_icon="🤖")

st.title("🤖 AI Chaos Observability Client")
st.markdown("Ask questions about your system's health, and the AI will query Grafana to answer.")

# Sidebar Configuration
with st.sidebar:
    st.header("Configuration")
    provider = st.radio("Select AI Provider", ["Ollama (Local)", "OpenAI (Cloud)"])
    
    api_key = ""
    model = ""
    
    if provider == "Ollama (Local)":
        model = st.text_input("Model Name", value="mistral-nemo")
        st.info("Ensure Ollama is running locally.")
    else:
        api_key = st.text_input("OpenAI API Key", type="password", value=os.getenv("OPENAI_API_KEY", ""))
        model = st.text_input("Model Name", value="gpt-4o")
        if not api_key:
            st.warning("Please enter your OpenAI API Key.")

# Chat Interface
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Handle user input
if prompt := st.chat_input("Analyze the system status..."):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate AI response
    with st.chat_message("assistant"):
        with st.spinner("Analyzing system metrics..."):
            response_text = ""
            tool_logs = []
            
            if provider == "Ollama (Local)":
                response_text, tool_logs = chat_with_ollama(prompt, model=model)
            else:
                if not api_key:
                    st.error("API Key required for OpenAI.")
                    st.stop()
                response_text, tool_logs = chat_with_openai(prompt, api_key, model=model)
            
            # Display Tool Logs in Expander
            if tool_logs:
                with st.expander("🛠️ Debug: Tool Execution Logs"):
                    for log in tool_logs:
                        if "args" in log:
                            st.write(f"**Calling Tool:** `{log['name']}`")
                            st.json(log['args'])
                        elif "result" in log:
                            st.write("**Result:**")
                            st.json(log['result'])
                            st.divider()

            st.markdown(response_text)
            st.session_state.messages.append({"role": "assistant", "content": response_text})
