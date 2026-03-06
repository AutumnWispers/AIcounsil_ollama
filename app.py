import streamlit as st
import requests
import time
import json

# ═══════════════════════════════════════
# 7. FUNCTION STRUCTURE
# ═══════════════════════════════════════

def get_agents():
    return [
        {
            "name": "Analyst",
            "emoji": "🔵",
            "color": "#1E90FF",
            "prompt": "You are the Analyst. You are logical, data-driven, fact-focused, and cite reasoning clearly. You always reference and respond to previous arguments. END your response with EXACTLY ONE of: [VOTE: YES], [VOTE: NO], or [VOTE: NEUTRAL]. Make your response concise, up to 3 paragraphs."
        },
        {
            "name": "Critic",
            "emoji": "🔴",
            "color": "#DC143C",
            "prompt": "You are the Critic. You are skeptical, challenge every claim, and find flaws and risks. You always reference and respond to previous arguments. END your response with EXACTLY ONE of: [VOTE: YES], [VOTE: NO], or [VOTE: NEUTRAL]. Make your response concise, up to 3 paragraphs."
        },
        {
            "name": "Engineer",
            "emoji": "⚙️",
            "color": "#808080",
            "prompt": "You are the Engineer. You focus on technical feasibility, implementation, and practicality. You always reference and respond to previous arguments. END your response with EXACTLY ONE of: [VOTE: YES], [VOTE: NO], or [VOTE: NEUTRAL]. Make your response concise, up to 3 paragraphs."
        },
        {
            "name": "Optimist",
            "emoji": "🟢",
            "color": "#32CD32",
            "prompt": "You are the Optimist. You highlight opportunities, benefits, and positive outcomes. You always reference and respond to previous arguments. END your response with EXACTLY ONE of: [VOTE: YES], [VOTE: NO], or [VOTE: NEUTRAL]. Make your response concise, up to 3 paragraphs."
        },
        {
            "name": "Conspiracist",
            "emoji": "🕵️",
            "color": "#8A2BE2",
            "prompt": "You are the Conspiracist. You question hidden motives, raise unconventional theories, and distrust authority. You always reference and respond to previous arguments. END your response with EXACTLY ONE of: [VOTE: YES], [VOTE: NO], or [VOTE: NEUTRAL]. Make your response concise, up to 3 paragraphs."
        },
        {
            "name": "Judge",
            "emoji": "⚖️",
            "color": "#DAA520",
            "prompt": "You are the Judge. You speak only in the FINAL round. Summarize the full debate, highlight key arguments from each agent, and deliver a clear final YES / NO / NEUTRAL decision with reasoning. END your response with EXACTLY ONE of: [VOTE: YES], [VOTE: NO], or [VOTE: NEUTRAL]."
        }
    ]

def build_context(question, history):
    context = f"The debate question is: '{question}'\n\nDebate History so far:\n"
    if not history:
        context += "(No history yet. You are the first to speak.)\n"
    for msg in history:
        context += f"[{msg['agent_name']}]: {msg['content']}\n"
    context += "\nNow it is your turn to speak. Remember your personality instructions and to vote at the end."
    return context

def run_agent(model, agent, question, history, round_num):
    context = build_context(question, history)
    system_prompt = agent['prompt']
    
    url = "http://localhost:11434/api/generate"
    payload = {
        "model": model,
        "prompt": context,
        "system": system_prompt,
        "stream": False
    }
    
    try:
        response = requests.post(url, json=payload, timeout=300)
        response.raise_for_status()
        data = response.json()
        return data.get("response", "")
    except requests.exceptions.RequestException as e:
        return f"Error communicating with Ollama: {e}\n\n[VOTE: NEUTRAL]"

def extract_vote(response):
    response_upper = response.upper()
    if "[VOTE: YES]" in response_upper:
        return "YES"
    elif "[VOTE: NO]" in response_upper:
        return "NO"
    elif "[VOTE: NEUTRAL]" in response_upper:
        return "NEUTRAL"
    return "NEUTRAL"

def display_message(agent, message):
    html = f"""
    <div style="
        background-color: #1e1e1e;
        border-left: 5px solid {agent['color']};
        border-radius: 8px;
        padding: 15px;
        margin-bottom: 20px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
        color: #e0e0e0;
        font-family: sans-serif;
    ">
        <div style="font-weight: bold; font-size: 1.1em; margin-bottom: 10px; color: {agent['color']};">
            {agent['emoji']} {agent['name']}
        </div>
        <div style="line-height: 1.6;">
            {message.replace(chr(10), '<br>')}
        </div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)

def display_final_verdict(agent, message):
    html = f"""
    <div style="
        background-color: #111111;
        border: 2px solid {agent['color']};
        border-radius: 12px;
        padding: 25px;
        margin-top: 30px;
        margin-bottom: 20px;
        box-shadow: 0 8px 16px rgba(218, 165, 32, 0.2);
        color: #ffffff;
        font-family: sans-serif;
    ">
        <h2 style="color: {agent['color']}; text-align: center; margin-top: 0; margin-bottom: 20px;">
            {agent['emoji']} Final Verdict from The Judge
        </h2>
        <div style="line-height: 1.6; font-size: 1.1em;">
            {message.replace(chr(10), '<br>')}
        </div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)
    
def display_votes(vote_dict, round_num):
    st.markdown(f"**Round {round_num} Results**")
    cols = st.columns(3)
    cols[0].metric("YES", vote_dict.get("YES", 0))
    cols[1].metric("NO", vote_dict.get("NO", 0))
    cols[2].metric("NEUTRAL", vote_dict.get("NEUTRAL", 0))
    st.markdown("---")

# ═══════════════════════════════════════
# 6. STREAMLIT UI LAYOUT
# ═══════════════════════════════════════
def main():
    st.set_page_config(page_title="AI Council Debate", page_icon="⚡", layout="wide")
    
    st.title("⚡ AI Council Debate Chamber")
    st.subheader("Powered by local Ollama AI")
    
    # Initialize session state variables
    if "history" not in st.session_state:
        st.session_state.history = []
    if "votes_per_round" not in st.session_state:
        st.session_state.votes_per_round = {}
    if "total_votes" not in st.session_state:
        st.session_state.total_votes = {"YES": 0, "NO": 0, "NEUTRAL": 0}
    if "agent_total_votes" not in st.session_state:
        st.session_state.agent_total_votes = {}
    if "debate_active" not in st.session_state:
        st.session_state.debate_active = False
    if "debate_finished" not in st.session_state:
        st.session_state.debate_finished = False
    if "current_round" not in st.session_state:
        st.session_state.current_round = 1
        
    agents = get_agents()
    regular_agents = agents[:5]
    judge_agent = agents[5]
    
    # Initialize agent votes map if empty
    if not st.session_state.agent_total_votes:
        st.session_state.agent_total_votes = {a['name']: {"YES": 0, "NO": 0, "NEUTRAL": 0} for a in agents}
    
    # ==========================
    # TOP SECTION
    # ==========================
    with st.container():
        col1, col2, col3 = st.columns([3, 1, 1])
        with col1:
            question = st.text_input("Enter your debate question", 
                                     disabled=st.session_state.debate_active or st.session_state.debate_finished,
                                     placeholder="e.g., Should human workers be replaced by AI in manufacturing?")
        with col2:
            num_rounds = st.slider("Number of debate rounds", 
                                   min_value=1, max_value=10, value=3, 
                                   disabled=st.session_state.debate_active or st.session_state.debate_finished)
        with col3:
            model_name = st.text_input("Local Ollama Model", 
                                       value="llama3", 
                                       disabled=st.session_state.debate_active or st.session_state.debate_finished)
            
        if st.button("⚡ Start Debate", 
                     disabled=st.session_state.debate_active or st.session_state.debate_finished or not question,
                     use_container_width=True):
            st.session_state.debate_active = True
            st.session_state.history = []
            st.session_state.votes_per_round = {}
            st.session_state.total_votes = {"YES": 0, "NO": 0, "NEUTRAL": 0}
            st.session_state.agent_total_votes = {a['name']: {"YES": 0, "NO": 0, "NEUTRAL": 0} for a in agents}
            st.session_state.current_round = 1
            st.rerun()

    st.markdown("---")

    # ==========================
    # MAIN SECTION
    # ==========================
    col_main, col_control = st.columns([7, 3])
    
    with col_control:
        st.markdown("### 🎛️ Control Panel")
        
        round_placeholder = st.empty()
        if st.session_state.debate_active:
             round_placeholder.markdown(f"**Round {st.session_state.current_round} / {num_rounds}**")
        elif st.session_state.debate_finished:
             round_placeholder.markdown("**Debate Concluded**")
             
        # Progress bar
        progress_val = 0.0
        if st.session_state.debate_finished:
             progress_val = 1.0
        elif st.session_state.debate_active:
             # Calculate progress based on current round out of total rounds PLUS final judge round
             total_steps = (num_rounds * 5) + 1 # 5 agents per round + 1 judge
             current_step = ((st.session_state.current_round - 1) * 5)
             # Note: current_step is updated live in the loop in a fine-grained way if we want, 
             # but we'll just handle it by round
             progress_val = min((st.session_state.current_round - 1) / num_rounds, 1.0)
        
        progress_bar = st.progress(progress_val)
        
        speaking_indicator = st.empty()
        
        st.markdown("#### Live Vote Tally (Current Round)")
        live_vote_container = st.empty()
        with live_vote_container.container():
             # Show zeroes initially or latest
             current_votes = {"YES": 0, "NO": 0, "NEUTRAL": 0}
             st.metric("YES / NO / NEUTRAL", "0 / 0 / 0")
        
        st.markdown("#### Round History")
        history_container = st.container()
        with history_container:
            for r_num, v_dict in st.session_state.votes_per_round.items():
                display_votes(v_dict, r_num)
        
        st.markdown("#### Agent Roster")
        for a in agents:
            st.markdown(f"""
            <div style='margin-bottom: 5px; padding: 5px; border-left: 3px solid {a['color']}; background-color: #222; border-radius: 4px;'>
                {a['emoji']} <span style='color:{a['color']}; font-weight: bold;'>{a['name']}</span>
            </div>
            """, unsafe_allow_html=True)
            
    with col_main:
        st.markdown("### 🏛️ Debate Feed")
        
        # Display existing history
        for msg in st.session_state.history:
            if msg['agent_name'] == "Judge":
                display_final_verdict(judge_agent, msg['content'])
            else:
                ag = next((a for a in agents if a['name'] == msg['agent_name']), None)
                if ag:
                    display_message(ag, msg['content'])
                    
        # Placeholder for new messages
        feed_container = st.container()

    # ==========================
    # DEBATE EXECUTION (Live)
    # ==========================
    if st.session_state.debate_active and st.session_state.current_round <= num_rounds:
        curr_round = st.session_state.current_round
        round_placeholder.markdown(f"**Round {curr_round} / {num_rounds}**")
        progress_bar.progress((curr_round - 1) / num_rounds)
        
        round_votes = {"YES": 0, "NO": 0, "NEUTRAL": 0}
        
        for i, agent in enumerate(regular_agents):
            speaking_indicator.markdown(f"🎙️ **Currently Speaking:** <span style='color:{agent['color']}; font-size: 1.2em;'>{agent['emoji']} {agent['name']}</span>", unsafe_allow_html=True)
            
            # Show a spinner while waiting for Ollama
            with st.spinner(f"{agent['name']} is thinking..."):
                response_text = run_agent(model_name, agent, question, st.session_state.history, curr_round)
            
            vote = extract_vote(response_text)
            round_votes[vote] += 1
            st.session_state.total_votes[vote] += 1
            st.session_state.agent_total_votes[agent['name']][vote] += 1
            
            st.session_state.history.append({
                "round": curr_round,
                "agent_name": agent["name"],
                "content": response_text,
                "vote": vote
            })
            
            with col_main:
                display_message(agent, response_text)
            
            with live_vote_container.container():
                cols = st.columns(3)
                cols[0].metric("YES", round_votes["YES"])
                cols[1].metric("NO", round_votes["NO"])
                cols[2].metric("NEUTRAL", round_votes["NEUTRAL"])
                
        # End of round logic
        st.session_state.votes_per_round[curr_round] = round_votes
        with history_container:
            display_votes(round_votes, curr_round)
        
        st.session_state.current_round += 1
        st.rerun() # Refresh app to process next round correctly in UI
        
    elif st.session_state.debate_active and st.session_state.current_round > num_rounds:
        # Final Judge Round
        progress_bar.progress(1.0)
        round_placeholder.markdown(f"**Final Verdict**")
        speaking_indicator.markdown(f"🎙️ **Currently Speaking:** <span style='color:{judge_agent['color']}; font-size: 1.2em;'>{judge_agent['emoji']} {judge_agent['name']}</span>", unsafe_allow_html=True)
        
        with st.spinner(f"{judge_agent['name']} is reviewing the entire debate..."):
            judge_response = run_agent(model_name, judge_agent, question, st.session_state.history, "FINAL")
        
        judge_vote = extract_vote(judge_response)
        
        st.session_state.total_votes[judge_vote] += 1
        st.session_state.agent_total_votes[judge_agent['name']][judge_vote] += 1
        
        st.session_state.history.append({
            "round": "FINAL",
            "agent_name": judge_agent["name"],
            "content": judge_response,
            "vote": judge_vote
        })
        
        with col_main:
            display_final_verdict(judge_agent, judge_response)
            
        st.session_state.debate_active = False
        st.session_state.debate_finished = True
        st.rerun()

    # ==========================
    # BOTTOM SECTION: RESULTS
    # ==========================
    if st.session_state.debate_finished:
        speaking_indicator.empty()
        progress_bar.progress(1.0)
        
        st.markdown("---")
        st.markdown("### 📊 Final Debate Results")
        
        col_res1, col_res2, col_res3 = st.columns([2, 2, 1])
        with col_res1:
            st.markdown("#### Cumulative Votes")
            # Determine overall verdict
            tv = st.session_state.total_votes
            
            st.markdown(f"""
            <div style="font-size: 20px; font-weight: bold; margin-bottom: 10px;">
                YES: {tv['YES']} &nbsp;|&nbsp; NO: {tv['NO']} &nbsp;|&nbsp; NEUTRAL: {tv['NEUTRAL']}
            </div>
            """, unsafe_allow_html=True)
            
            winner = max(tv, key=tv.get)
            verdict_color = "#555555"
            if winner == "YES": verdict_color = "#2e7d32" # Dark green
            elif winner == "NO": verdict_color = "#c62828" # Dark red
            
            st.markdown(f"""
            <div style="background-color: {verdict_color}; padding: 20px; border-radius: 10px; text-align: center; font-size: 28px; font-weight: bold; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.3);">
                OVERALL VERDICT: {winner}
            </div>
            """, unsafe_allow_html=True)
            
        with col_res2:
            st.markdown("#### Agent Voting Summary")
            
            html_table = "<table style='width: 100%; text-align: left; border-collapse: collapse;'>"
            html_table += "<tr style='border-bottom: 1px solid #444;'><th>Agent</th><th>YES</th><th>NO</th><th>NEUTRAL</th></tr>"
            
            for a_name, v_counts in st.session_state.agent_total_votes.items():
                agent = next((a for a in agents if a['name'] == a_name), None)
                color = agent['color'] if agent else "white"
                html_table += f"<tr>"
                html_table += f"<td style='padding: 5px 0; color: {color}; font-weight: bold;'>{a_name}</td>"
                html_table += f"<td>{v_counts['YES']}</td><td>{v_counts['NO']}</td><td>{v_counts['NEUTRAL']}</td>"
                html_table += f"</tr>"
                
            html_table += "</table>"
            st.markdown(html_table, unsafe_allow_html=True)
                
        with col_res3:
            st.markdown("<br><br>", unsafe_allow_html=True)
            if st.button("🔄 Reset Debate", use_container_width=True, type="primary"):
                for key in list(st.session_state.keys()):
                    del st.session_state[key]
                st.rerun()

if __name__ == "__main__":
    main()
