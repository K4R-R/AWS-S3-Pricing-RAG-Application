# from src.data_loader import load_all_documents
# from src.embedding import EmbeddingPipeline
from src.vector_store import VectorStore
from src.search import AdvancedRAGPipeline
import streamlit as st
import re
import time

# Initialize vector store and RAG pipeline
if 'vector_store' not in st.session_state:
    vector_store = VectorStore()
    adv_rag = AdvancedRAGPipeline(vector_store.retrieve)
    st.session_state.vector_store = vector_store
    st.session_state.adv_rag = adv_rag
    
# Always create local references (every run)
vector_store = st.session_state.vector_store
adv_rag = st.session_state.adv_rag

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": "Let's start chatting!"}]

st.header("RAG Application for Amazon S3 Pricing")

st.caption("The model uses 'llama-3.1-8b-instant' model from Groq and retrieves documents from chroma vector store.")

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Accept user input
if prompt := st.chat_input("What is up?"):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    # Display user message in chat message container
    with st.chat_message("user"):
        st.markdown(prompt)

    # Display assistant response in chat message container
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        llm_response = adv_rag.query(prompt)
        print('[DEBUG] history:', len(llm_response['history']))
        answer = llm_response['answer'].replace("\n", "  \n")
        
        # Stream words *and* whitespace (including newlines)
        for tok in re.findall(r"\S+|\s+", answer):   # word or whitespace
            full_response += tok
            # show a cursor only while streaming
            message_placeholder.markdown(full_response + "▌")
            if tok.strip():                             # delay only after words
                time.sleep(0.05)
        message_placeholder.markdown(full_response)
    # Add assistant response to chat history
    st.session_state.messages.append({"role": "assistant", "content": full_response})

    
