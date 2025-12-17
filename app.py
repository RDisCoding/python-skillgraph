import streamlit as st
import requests
from code_editor import code_editor

# Constants
API_URL = "http://127.0.0.1:8000"
USER_ID = "candidate_1"

st.set_page_config(page_title="SkillGraph AI", layout="wide")

st.title("🧠 SkillGraph: The Adaptive AI Interviewer")

# --- Sidebar for Context ---
with st.sidebar:
    st.header("Debug Panel")
    if st.button("Check System Health"):
        try:
            res = requests.get(f"{API_URL}/health")
            st.success(f"System Online: {res.json()}")
        except:
            st.error("Backend is DOWN. Run 'uvicorn main:app' first.")

# --- Main Interaction Area ---
st.subheader("Current Interview Question")

# 1. State Management (Remembering the question)
if "current_question" not in st.session_state:
    st.session_state.current_question = None
    st.session_state.current_concept = None

# 2. Button to Get a Question
col1, col2 = st.columns([1, 3])
with col1:
    concept = st.selectbox("Choose Topic", ["Variables", "Loops", "Functions", "Recursion"])
    difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"])
    
    if st.button("Start Interview"):
        try:
            res = requests.post(f"{API_URL}/get-question", json={"concept": concept, "difficulty": difficulty})
            if res.status_code == 200:
                data = res.json()
                st.session_state.current_question = data["question"]
                st.session_state.current_concept = data["topic"]
                st.rerun()
            else:
                st.error("No question found for this criteria.")
        except Exception as e:
            st.error(f"Connection Error: {e}")

# 3. Display Question & Code Editor
with col2:
    if st.session_state.current_question:
        st.info(f"**Question:** {st.session_state.current_question}")
        
        # --- NEW EDITOR ---
        # This replaces st.text_area
        # It gives you a VS Code-like experience in the browser
        code_input = code_editor(
            "print('Write your code here')", 
            lang="python", 
            height=[15, 20], # Min/Max lines
            theme="dark"
        )
        
        # The editor returns a dictionary, we need the "text" part
        code_to_submit = code_input['text'] if code_input['type'] == "submit" or code_input['text'] else ""
        # Note: Ideally, rely on a separate button for submission to be safe
        
        if st.button("Submit Answer"):
            # Use 'code_input['text']' instead of the old variable
            with st.spinner("Running Code & AI Judge... (This takes ~10s)"):
                try:
                    payload = {
                        "user_id": USER_ID,
                        "question": st.session_state.current_question,
                        "concept": st.session_state.current_concept,
                        "code": code_input['text']  # <--- Get code from editor
                    }
                    res = requests.post(f"{API_URL}/submit", json=payload)
                    result = res.json()
                    
                    # Display Results
                    st.divider()
                    
                    # Show sandbox output with better visibility
                    sandbox_out = result.get("sandbox_output", "")
                    if sandbox_out:
                        st.subheader("🖥️ Sandbox Output:")
                        st.code(sandbox_out, language="text")
                    else:
                        st.warning("⚠️ No output from sandbox (code may not have printed anything)")
                    
                    assessment = result["ai_assessment"]
                    if assessment.get("verdict") == "PASS":
                        st.success(f"✅ VERDICT: PASS")
                        st.balloons()
                    else:
                        st.error(f"❌ VERDICT: FAIL")
                    
                    st.write(f"**AI Feedback:** {assessment.get('feedback')}")
                    
                    # NEW: Handle Auto-Advance
                    next_data = result.get("next_step")
                    
                    if next_data:
                        # Scenario A: Next Question Available
                        if "topic" in next_data:
                            st.session_state.current_question = next_data["question"]
                            st.session_state.current_concept = next_data["topic"]
                            st.success(next_data["message"])
                            st.rerun() # Refresh immediately
                        
                        # Scenario B: Game Over (Mastered Everything)
                        elif "message" in next_data:
                            st.balloons()
                            st.success(next_data["message"])
                            st.session_state.current_question = None # Clear the board
                    
                except Exception as e:
                    st.error(f"Error submitting: {e}")
    else:
        st.write("👈 Select a topic and click 'Start Interview' to begin.")
        