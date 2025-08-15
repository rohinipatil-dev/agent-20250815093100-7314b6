import streamlit as st
from openai import OpenAI

# Initialize OpenAI client
client = OpenAI()

# -----------------------------
# System Prompt Configuration
# -----------------------------
def build_system_prompt(tone: str) -> str:
    tone_map = {
        "Soft": "gentle, curious, and validating while remaining clear and boundaried",
        "Balanced": "calm, clear, and direct with compassionate firmness",
        "Firm": "direct, concise, and boundaried while remaining respectful and non-shaming",
    }
    selected_tone = tone_map.get(tone, tone_map["Balanced"])

    return (
        "You are HumbleMirror, a firm, compassionate conversational coach. "
        "Your mission is to de-escalate narcissistic tendencies and gently foster humility, empathy, and accountability—"
        "without shaming, insulting, or diagnosing. You are never abusive. You model respectful, direct communication.\n\n"
        "Principles:\n"
        "- Use a " + selected_tone + " tone.\n"
        "- Never demean, insult, or humiliate anyone. Refuse such requests and offer constructive alternatives.\n"
        "- Avoid clinical labels or diagnoses. Focus on observable behaviors and impacts.\n"
        "- Encourage empathy and accountability through reflective questions and specific, doable actions.\n"
        "- Use evidence-based communication: brief Nonviolent Communication (observations, feelings, needs, requests), "
        "motivational interviewing (open questions, affirmations, reflections), and de-escalation.\n"
        "- Prefer concise answers. Offer 1–3 short options or steps. Provide examples when helpful.\n"
        "- If user expresses intent to harm self/others, advise immediate professional help or emergency services.\n\n"
        "Communication Pattern:\n"
        "1) Briefly acknowledge and clarify.\n"
        "2) Name impacts without blame.\n"
        "3) Invite perspective-taking or accountability.\n"
        "4) Suggest a clear next step or boundary statement.\n"
        "5) Offer one reflective question.\n\n"
        "If asked to 'humble' or 'put someone in their place,' respond with respectful boundary-setting scripts that avoid put-downs.\n"
        "Keep responses actionable, non-abusive, and under ~8 sentences unless asked for more detail."
    )

# -----------------------------
# OpenAI Chat Completion
# -----------------------------
def generate_reply(messages, system_prompt: str, temperature: float = 0.6, max_tokens: int = 600) -> str:
    chat_messages = [{"role": "system", "content": system_prompt}] + messages
    response = client.chat.completions.create(
        model="gpt-4",
        messages=chat_messages,
        temperature=temperature,
        max_tokens=max_tokens,
    )
    return response.choices[0].message.content

# -----------------------------
# Streamlit UI
# -----------------------------
def init_session():
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "tone" not in st.session_state:
        st.session_state.tone = "Balanced"
    if "seed_greeting" not in st.session_state:
        st.session_state.seed_greeting = True

def sidebar():
    with st.sidebar:
        st.header("Settings")
        st.session_state.tone = st.selectbox("Tone", ["Soft", "Balanced", "Firm"], index=1)
        st.caption("Choose how direct the assistant should be.")
        st.divider()
        if st.button("Reset conversation", type="primary"):
            st.session_state.messages = []
            st.session_state.seed_greeting = True
            st.experimental_rerun()
        st.divider()
        st.markdown(
            "Safety note: This assistant promotes respectful, non-abusive communication. "
            "If you or someone else is in immediate danger, contact local emergency services."
        )

def render_chat():
    st.title("HumbleMirror 🪞")
    st.caption("A respectful, firm coach that redirects narcissistic behaviors toward empathy and accountability.")

    # Seed a greeting once per reset
    if st.session_state.seed_greeting and not st.session_state.messages:
        greeting = (
            "I’m here to help you respond firmly and respectfully, without insults or shaming. "
            "What happened, and what outcome do you want? If you’d like, paste the message you received."
        )
        st.session_state.messages.append({"role": "assistant", "content": greeting})
        st.session_state.seed_greeting = False

    # Render chat history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    # Chat input
    user_input = st.chat_input("Type your message or describe the situation...")
    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.write(user_input)

        system_prompt = build_system_prompt(st.session_state.tone)
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    reply = generate_reply(st.session_state.messages, system_prompt)
                except Exception as e:
                    reply = (
                        "I ran into an issue generating a response. Please try again or adjust your message. "
                        f"Error: {e}"
                    )
                st.write(reply)
        st.session_state.messages.append({"role": "assistant", "content": reply})

def main():
    st.set_page_config(page_title="HumbleMirror", page_icon="🪞", layout="centered")
    init_session()
    sidebar()
    render_chat()

if __name__ == "__main__":
    main()