import streamlit as st
import requests
import pandas as pd
import subprocess
import time

# --- Configuration ---
API_URL = "http://127.0.0.1:8000"

# --- Streamlit UI Components ---
st.set_page_config(
    page_title="AI-Powered Data Analyst Assistant",
    page_icon="📊",
    layout="wide",
)

# Use custom CSS to set the multicolor theme with a gradient background
st.markdown(
    """
    <style>
        /* General page background with a soft gradient */
        .stApp {
    background: linear-gradient(135deg, #E2725B, #FFD700);
    background-attachment: fixed;
}
        
        /* Make sure the main content block matches */
        .main .block-container {
            background-color: transparent;
        }
        
        /* Headers and other major text */
        h1, h2, h3 {
            color: #2C3E50;
            text-shadow: 1px 1px 2px rgba(255,255,255,0.5);
        }
        
        /* Buttons with a medium teal color */
        .stButton > button {
            background-color: #4B0082;
            border-color: #6A0DAD;
            color: #FFFFFF;
            padding: 10px 24px;
            border-radius: 8px;
            border: 1px solid #16A085;
            transition: all 0.3s ease;
        }
        
        .stButton > button:hover {
            background-color: #16A085;
            border-color: #16A085;
            transform: translateY(-2px);
        }
        
        /* Inner containers with medium-light colors */
        .st-emotion-cache-1c7y3v2, 
        .st-emotion-cache-1r651z9, 
        .st-emotion-cache-13vnf47, 
        .st-emotion-cache-10ohe9a {
            background-color: #EAFAF1; /* Soft mint green */
            padding: 1rem;
            border-radius: 12px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.05);
            border: 1px solid #D0ECE7;
        }
        
        /* File uploader container */
        .st-emotion-cache-13vnf47 {
            background-color: #FEF9E7; /* Soft yellow */
            border: 1px solid #F9E79F;
        }
        
        /* Chat message containers */
        .stChatMessage {
            border-radius: 12px;
            padding: 1rem;
            margin-bottom: 1rem;
        }
        
        /* User message styling */
        .stChatMessage[data-testid="stChatMessage"]:nth-child(odd) {
            background-color: #E8F4FD; /* Soft blue */
            border: 1px solid #AED6F1;
        }
        
        /* Assistant message styling */
        .stChatMessage[data-testid="stChatMessage"]:nth-child(even) {
            background-color: #FDEBD0; /* Soft orange */
            border: 1px solid #FAD7A0;
        }
        
        /* Input text area background */
        .stTextInput > div > div > input {
           background: linear-gradient(135deg, #D6EAF8, #85C1E9);
             border: 1px solid #D6DBDF;
        }
        
        /* Chat input container */
        .stChatInputContainer {
            background-color: transparent;
        }
        
        /* Text color inside all containers */
        p, .css-1l2d8k7, .css-1g50z7v, .css-q4y01y, .css-1g50z7v-st-emotion-cache-1g50z7v {
            color: #2C3E50;
        }
        
        /* Expander styling */
        .st-expander {
            background-color: #F8F9F9;
            border: 1px solid #D6DBDF;
            border-radius: 8px;
        }
        
        /* Dataframe styling */
        .stDataFrame {
            border: 1px solid #D6DBDF;
            border-radius: 8px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("📊 AI-Powered Data Analyst Assistant")
st.subheader("Upload your data and get AI-powered insights with natural language queries.")

# --- Session State Management ---

if 'file_uploaded' not in st.session_state:
    st.session_state.file_uploaded = False
if 'file_name' not in st.session_state:
    st.session_state.file_name = None
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'query_results' not in st.session_state:
    st.session_state.query_results = None

# --- Functionality ---

def run_backend_server():
    """Run the FastAPI server as a subprocess."""
    try:
        requests.get(API_URL)
    except requests.exceptions.ConnectionError:
        st.info("Starting backend server...")
        subprocess.Popen(["uvicorn", "main:app", "--reload"])
        time.sleep(3)

def upload_file(uploaded_file):
    """Handles file upload to the FastAPI backend."""
    if uploaded_file is not None:
        files = {'file': uploaded_file.getvalue()}
        response = requests.post(f"{API_URL}/upload-csv/", files=files)
        if response.status_code == 200:
            st.session_state.file_uploaded = True
            st.session_state.file_name = uploaded_file.name
            st.success(f"Successfully uploaded '{uploaded_file.name}'! 🎉")
        else:
            st.error(f"Error uploading file: {response.json().get('detail')}")

def handle_query(user_query):
    """Sends user query to the backend model and updates the chat history."""
    response = requests.post(f"{API_URL}/query/", params={"user_query": user_query})
    
    if response.status_code == 200:
        data = response.json()
        st.session_state.query_results = data.get("results")
        
        model_response = {
            "query": data.get("query"),
            "insight": data.get("insight")
        }
        st.session_state.chat_history.append({"user": user_query, "assistant": model_response})
    else:
        st.error(f"Error processing query: {response.json().get('detail')}")

def display_chat_history():
    """Displays the chat history with user queries and assistant responses."""
    for chat in st.session_state.chat_history:
        with st.chat_message("user"):
            st.markdown(chat["user"])
        with st.chat_message("assistant"):
            st.markdown(chat["assistant"]["insight"])
            with st.expander("Show SQL Query"):
                st.code(chat["assistant"]["query"], language="sql")
    
    if st.session_state.query_results is not None:
        st.write("---")
        st.subheader("Query Results:")
        try:
            df = pd.DataFrame(st.session_state.query_results)
            st.dataframe(df, use_container_width=True)
        except ValueError:
            st.warning("Could not display results in a table. Here is the raw data:")
            st.json(st.session_state.query_results)

# --- Main App Flow ---

run_backend_server()

# --- File Upload Section ---
st.header("1. Upload your data file")
uploaded_file = st.file_uploader("Choose a CSV file", type=['csv'])
if uploaded_file is not None:
    upload_file(uploaded_file)
    st.session_state.query_results = None

# --- Query Section ---
st.header("2. Ask a question about your data")
if st.session_state.file_uploaded:
    user_query = st.chat_input(f"Ask a question about your data in '{st.session_state.file_name}'...")
    
    if user_query:
        handle_query(user_query)
        
    display_chat_history()