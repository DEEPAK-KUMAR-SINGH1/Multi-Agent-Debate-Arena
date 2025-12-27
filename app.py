import streamlit as st
from engine import debate_app

st.set_page_config(page_title="AI Debate DAG", layout="wide")

# SIDEBAR: SYSTEM INFO 
with st.sidebar:
    st.title("⚙️ System Architecture")
    st.info("**Agent A:** Scientist (Mistral)")
    st.success("**Agent B:** Philosopher (Gemini Pro)")
    st.warning("**Judge:** Analysis (Mistral)")
    st.divider()
    st.write("**Constraints:**")
    st.write("- Strict 8-round alternation")
    st.write("- Relevant memory slicing")
    st.write("- Persistent JSON logging")



# MAIN UI 
st.title("⚖️ Multi-Agent Debate Arena")
topic = st.text_input("Enter Topic for Debate:", placeholder="e.g., Should space exploration be privatized?")

if st.button("🚀 Start Systemic Debate"):
    if len(topic) < 5:
        st.error("Topic is too short for a logical debate.")
    else:
        initial_state = {
            "messages": [], "round_count": 0, "topic": topic,
            "memory_snapshots": [], "next_agent": "AgentA"
        }
        
        status_bar = st.progress(0)
        round_text = st.empty()
        chat_container = st.container()

        # Stream the Graph
        for event in debate_app.stream(initial_state):
            for node, output in event.items():
                # Display Turn Info
                if "round_count" in output:
                    rc = output['round_count']
                    status_bar.progress(rc / 8)
                    round_text.markdown(f"### 🔄 Round {rc} of 8")

                # Show Message
                if "messages" in output:
                    msg = output["messages"][-1]
                    name = getattr(msg, 'name', 'System')
                    with chat_container:
                        with st.chat_message(name.lower()):
                            st.subheader(name)
                            st.write(msg.content)
        
        st.balloons()
        st.success("Debate Concluded. Log file generated in project folder.")