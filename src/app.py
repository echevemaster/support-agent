import streamlit as st
import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

import tempfile
from datetime import datetime
from agent import app as agent_app  # Import the compiled graph
from models import IncidentRequest

st.set_page_config(page_title="Intelligent Support Agent", layout="wide")

st.title("🤖 Intelligent Support Agent")
st.markdown("Describe your issue below. You can attach images references.")

# --- Sidebar for Context ---
with st.sidebar:
    st.header("User Context")
    user_id = st.text_input("User ID", value="alice@example.com")
    user_role = st.selectbox("Role", ["admin", "developer", "customer"])

# --- Main Input ---
col1, col2 = st.columns([2, 1])

with col1:
    issue_description = st.text_area("What's happening?", height=150, placeholder="e.g., The payment system is returning 500 errors...")
    uploaded_files = st.file_uploader("Attach Screenshots", accept_multiple_files=True, type=['png', 'jpg', 'jpeg'])

    analyze_btn = st.button("Analyze Incident", type="primary")

# --- Processing ---
if analyze_btn and issue_description:
    with st.spinner("Agent is analyzing request..."):
        # Save uploaded files temporarily
        image_paths = []
        if uploaded_files:
            temp_dir = tempfile.mkdtemp()
            for uploaded_file in uploaded_files:
                file_path = os.path.join(temp_dir, uploaded_file.name)
                with open(file_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                image_paths.append(file_path)
        
        # Prepare Request
        req = IncidentRequest(
            text=issue_description,
            image_paths=image_paths,
            video_paths=[], # Video can be added similarly
            user_id=user_id,
            user_role=user_role,
            timestamp=datetime.now().isoformat()
        )
        
        # Invoke Agent
        try:
            st.info("Debugging: Starting Agent Invocation...")
            # We explicitly pass the inputs. 
            async def run_agent():
                return await agent_app.ainvoke({"request": req, "messages": []})

            result = asyncio.run(run_agent())
            
            analysis = result.get("analysis")
            messages = result.get("messages", [])
            
            # --- Display Results ---
            st.divider()
            
            if analysis:
                st.subheader(f"✅ Analysis Complete: {analysis.priority}")
                
                # Metrics Row
                m1, m2, m3 = st.columns(3)
                m1.metric("Type", analysis.incident_type)
                m2.metric("Domain", analysis.domain or "N/A")
                m3.metric("Confidence", f"{analysis.confidence_score:.2f}")
                
                # Detailed Analysis
                st.info(analysis.summary)
                with st.expander("See Reasoning & Impact", expanded=True):
                    st.markdown(f"**Reasoning:** {analysis.priority_reasoning}")
                    st.markdown(f"**Impact:** {analysis.impact_analysis}")
            
            if messages:
                st.subheader("🛠️ Tools Executed")
                for msg in messages:
                    if hasattr(msg, 'tool_calls') and msg.tool_calls:
                        for tool_call in msg.tool_calls:
                            st.code(f"Tool Called: {tool_call['name']}\nArgs: {tool_call['args']}", language="json")
                    
                    if hasattr(msg, 'role') and msg.role == 'tool':
                         st.success(f"Tool Result: {msg.content}")

        except Exception as e:
            st.error(f"An error occurred during analysis: {e}")
            if "API key not valid" in str(e):
                st.warning("Please check your GOOGLE_API_KEY in the .env file.")

elif analyze_btn and not issue_description:
    st.warning("Please enter a description.")
