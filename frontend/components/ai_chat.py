"""
Floating AI Chat Assistant Component
"""
import streamlit as st
import asyncio


def render_floating_chat():
    """Render AI chat assistant in an expander"""
    
    # Initialize session state
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    
    # Custom CSS for better styling
    st.markdown("""
    <style>
        .chat-user { 
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 12px 16px;
            border-radius: 18px;
            margin: 8px 0;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .chat-assistant { 
            background: #F8F9FA;
            border: 1px solid #E9ECEF;
            padding: 12px 16px;
            border-radius: 18px;
            margin: 8px 0;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        }
        .stExpander {
            border: 2px solid #667eea;
            border-radius: 12px;
            box-shadow: 0 4px 12px rgba(102, 126, 234, 0.15);
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Collapsible chat window
    with st.expander("🤖 AI Financial Assistant - Click to Chat", expanded=True):
        # Clear button
        if st.button("🗑️ Clear Chat", key="clear_chat"):
            st.session_state.chat_history = []
            st.rerun()
        
        st.markdown("---")
        
        # Display chat history
        if not st.session_state.chat_history:
            st.info("👋 Hello! I'm your AI Financial Assistant. Ask me anything about your finances!")
        else:
            for msg in st.session_state.chat_history:
                if msg["role"] == "user":
                    st.markdown(f'<div class="chat-user">**You:** {msg["content"]}</div>', unsafe_allow_html=True)
                else:
                    agent_icon = msg.get("agent_icon", "🤖")
                    st.markdown(f'<div class="chat-assistant">{agent_icon} **Assistant:** {msg["content"]}</div>', unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Chat input
        with st.form("chat_form", clear_on_submit=True):
            user_input = st.text_input("Ask me anything...", placeholder="e.g., What's my total balance?", key="chat_input")
            send_button = st.form_submit_button("Send 📤")
            
            if send_button and user_input:
                # Add user message
                st.session_state.chat_history.append({
                    "role": "user",
                    "content": user_input
                })
                
                # Get AI response
                with st.spinner("Thinking..."):
                    try:
                        # Convert history to proper format
                        conversation = [
                            {"role": msg["role"], "content": msg["content"]}
                            for msg in st.session_state.chat_history[-10:]
                        ]
                        
                        response = asyncio.run(
                            st.session_state.api_client.send_chat_message(
                                user_id=st.session_state.user_id,
                                message=user_input,
                                conversation_history=conversation
                            )
                        )
                        
                        # Add assistant response
                        st.session_state.chat_history.append({
                            "role": "assistant",
                            "content": response["message"],
                            "agent_icon": response.get("metadata", {}).get("agent_icon", "🤖")
                        })
                        
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {str(e)}")
