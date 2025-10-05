import streamlit as st
import os
from dotenv import load_dotenv
from utils.ai_models import AIModelManager
from utils.image_handler import ImageHandler
from utils.voice_handler import VoiceHandler
import base64
from io import BytesIO
from datetime import datetime

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="OmniMind AI Chatbot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state first (before using it)
if 'theme' not in st.session_state:
    st.session_state.theme = "Light"
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'show_no_history_msg' not in st.session_state:
    st.session_state.show_no_history_msg = False
if 'expanded_guide' not in st.session_state:
    st.session_state.expanded_guide = None
if 'openai_key' not in st.session_state:
    st.session_state.openai_key = os.getenv('OPENAI_API_KEY', '')
if 'gemini_key' not in st.session_state:
    st.session_state.gemini_key = os.getenv('GEMINI_API_KEY', '')
if 'groq_key' not in st.session_state:
    st.session_state.groq_key = os.getenv('GROQ_API_KEY', '')

# Theme-based CSS
if st.session_state.theme == "Dark":
    bg_color = "#0e1117"
    text_color = "#ffffff"
    secondary_bg = "#262730"
    user_msg_bg = "#2c3e50"
    user_msg_border = "#3498db"
    assistant_msg_bg = "#34495e"
    assistant_msg_border = "#9b59b6"
    header_text_color = "#ffffff"
    sidebar_bg = "#1a1d24"
else:
    bg_color = "#ffffff"
    text_color = "#000000"
    secondary_bg = "#f0f2f6"
    user_msg_bg = "#e3f2fd"
    user_msg_border = "#2196f3"
    assistant_msg_bg = "#f3e5f5"
    assistant_msg_border = "#9c27b0"
    header_text_color = "#666666"
    sidebar_bg = "#f0f2f6"

# Custom CSS for modern UI with theme support
st.markdown(f"""
<style>
    /* Main app background */
    .stApp {{
        background-color: {bg_color};
        color: {text_color};
    }}

    /* Sidebar */
    [data-testid="stSidebar"] {{
        background-color: {sidebar_bg};
    }}

    [data-testid="stSidebar"] * {{
        color: {text_color} !important;
    }}

    /* Main content area */
    .main .block-container {{
        background-color: {bg_color};
        color: {text_color};
    }}

    /* Headers */
    h1, h2, h3, h4, h5, h6 {{
        color: {text_color} !important;
    }}

    .main-header {{
        font-size: 2.5rem;
        font-weight: bold;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        padding: 1rem 0;
    }}

    /* Chat messages */
    .chat-message {{
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        display: flex;
        flex-direction: column;
    }}
    .user-message {{
        background-color: {user_msg_bg};
        border-left: 5px solid {user_msg_border};
        color: {text_color};
    }}
    .assistant-message {{
        background-color: {assistant_msg_bg};
        border-left: 5px solid {assistant_msg_border};
        color: {text_color};
    }}

    /* Buttons */
    .stButton>button {{
        width: 100%;
        border-radius: 0.5rem;
        font-weight: 600;
    }}

    /* Model badge */
    .model-badge {{
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 1rem;
        font-size: 0.75rem;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }}

    /* Text inputs and text areas */
    .stTextInput input, .stTextArea textarea {{
        background-color: {secondary_bg};
        color: {text_color};
        border-color: {user_msg_border};
    }}

    /* Select boxes - main container */
    .stSelectbox > div > div {{
        background-color: {secondary_bg} !important;
        color: {text_color} !important;
    }}

    /* Select box - all nested divs */
    .stSelectbox div {{
        background-color: {secondary_bg} !important;
        color: {text_color} !important;
    }}

    /* Select box input field */
    .stSelectbox input {{
        background-color: {secondary_bg} !important;
        color: {text_color} !important;
    }}

    /* Select box - dropdown menu popover - AGGRESSIVE */
    [data-baseweb="popover"] {{
        background-color: {secondary_bg} !important;
    }}

    [data-baseweb="popover"] * {{
        background-color: {secondary_bg} !important;
        color: {text_color} !important;
    }}

    /* Select box - dropdown options - AGGRESSIVE */
    [data-baseweb="menu"] {{
        background-color: {secondary_bg} !important;
    }}

    [data-baseweb="menu"] * {{
        background-color: {secondary_bg} !important;
        color: {text_color} !important;
    }}

    [data-baseweb="menu"] li {{
        background-color: {secondary_bg} !important;
        color: {text_color} !important;
    }}

    [data-baseweb="menu"] li * {{
        background-color: {secondary_bg} !important;
        color: {text_color} !important;
    }}

    /* Select box - dropdown option hover */
    [data-baseweb="menu"] li:hover {{
        background-color: {user_msg_bg} !important;
    }}

    [data-baseweb="menu"] li:hover * {{
        background-color: {user_msg_bg} !important;
        color: {text_color} !important;
    }}

    /* Select box - selected value display */
    [data-baseweb="select"] > div {{
        background-color: {secondary_bg} !important;
        color: {text_color} !important;
    }}

    [data-baseweb="select"] span {{
        color: {text_color} !important;
    }}

    [data-baseweb="select"] div {{
        background-color: {secondary_bg} !important;
        color: {text_color} !important;
    }}

    /* Info, warning, success boxes - FORCE white text */
    .stAlert {{
        background-color: {secondary_bg} !important;
    }}

    .stAlert > div {{
        color: {text_color} !important;
    }}

    .stAlert p, .stAlert li, .stAlert strong, .stAlert span {{
        color: {text_color} !important;
    }}

    /* Expander styling - NUCLEAR APPROACH TO REMOVE ALL BORDERS */
    .streamlit-expanderHeader {{
        background-color: {secondary_bg} !important;
        color: {text_color} !important;
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
    }}

    .streamlit-expanderContent {{
        background-color: {bg_color} !important;
        color: {text_color} !important;
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
        padding: 1rem !important;
    }}

    /* Fix expander container - REMOVE ALL BORDERS */
    [data-testid="stExpander"] {{
        background-color: transparent !important;
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
    }}

    [data-testid="stExpander"] > div {{
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
        background-color: transparent !important;
    }}

    [data-testid="stExpander"] details {{
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
        background-color: transparent !important;
    }}

    [data-testid="stExpander"] summary {{
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
        background-color: {secondary_bg} !important;
        padding: 0.5rem !important;
        border-radius: 0.25rem !important;
    }}

    [data-testid="stExpander"] div {{
        background-color: transparent !important;
        border: none !important;
        outline: none !important;
    }}

    [data-testid="stExpander"] * {{
        color: {text_color} !important;
        border-color: transparent !important;
    }}

    [data-testid="stMarkdownContainer"] p {{
        color: {text_color} !important;
    }}

    [data-testid="stMarkdownContainer"] li {{
        color: {text_color} !important;
    }}

    /* Placeholder text */
    ::placeholder {{
        color: {header_text_color} !important;
        opacity: 0.7;
    }}

    /* Input field focus */
    .stTextInput input:focus, .stTextArea textarea:focus {{
        border-color: {user_msg_border} !important;
    }}

    /* Force all paragraph and list text to theme color */
    p, li, span, strong, em {{
        color: {text_color} !important;
    }}

    /* Fix section headers with icons (like "Text Chat Interface") */
    .element-container {{
        background-color: transparent !important;
    }}

    [data-testid="stHeader"] {{
        background-color: {bg_color} !important;
    }}

    /* Remove any white backgrounds from containers */
    .block-container {{
        background-color: {bg_color} !important;
    }}

    .css-1d391kg, .css-12oz5g7, .css-1v0mbdj {{
        background-color: {bg_color} !important;
    }}

    /* Button styling for dark mode */
    .stButton button {{
        background-color: {secondary_bg} !important;
        color: {text_color} !important;
        border: 1px solid {user_msg_border} !important;
    }}

    .stButton button:hover {{
        background-color: {user_msg_bg} !important;
        border-color: {user_msg_border} !important;
    }}

    /* Download button */
    .stDownloadButton button {{
        background-color: {secondary_bg} !important;
        color: {text_color} !important;
        border: 1px solid {user_msg_border} !important;
    }}

    .stDownloadButton button:hover {{
        background-color: {user_msg_bg} !important;
    }}

    /* Slider styling */
    .stSlider > div > div > div {{
        background-color: {user_msg_border} !important;
    }}

    .stSlider [role="slider"] {{
        background-color: {user_msg_border} !important;
    }}

    /* File uploader - comprehensive styling */
    [data-testid="stFileUploader"] {{
        background-color: {secondary_bg} !important;
    }}

    [data-testid="stFileUploader"] section {{
        background-color: {secondary_bg} !important;
        border-color: {user_msg_border} !important;
    }}

    [data-testid="stFileUploader"] * {{
        color: {text_color} !important;
    }}

    /* File uploader label and text */
    [data-testid="stFileUploader"] label {{
        color: {text_color} !important;
    }}

    [data-testid="stFileUploader"] small {{
        color: {text_color} !important;
    }}

    /* Browse files button */
    [data-testid="stFileUploader"] button {{
        background-color: {user_msg_border} !important;
        color: {text_color} !important;
        border: 1px solid {user_msg_border} !important;
    }}

    [data-testid="stFileUploader"] button:hover {{
        background-color: {user_msg_bg} !important;
    }}

    /* Drag and drop text */
    [data-testid="stFileUploader"] span {{
        color: {text_color} !important;
    }}

    [data-testid="stFileUploader"] p {{
        color: {text_color} !important;
    }}

    /* Help icon tooltip styling */
    [data-testid="stTooltipIcon"] {{
        color: {user_msg_border} !important;
    }}

    [data-testid="stTooltipIcon"] svg {{
        fill: {user_msg_border} !important;
        color: {user_msg_border} !important;
    }}

    /* Tooltip content - fix text visibility */
    [role="tooltip"] {{
        background-color: {secondary_bg} !important;
        color: {text_color} !important;
        border: 1px solid {user_msg_border} !important;
    }}

    [role="tooltip"] * {{
        color: {text_color} !important;
    }}

    .stTooltipContent {{
        background-color: {secondary_bg} !important;
        color: {text_color} !important;
    }}

    /* Tabs styling */
    .stTabs {{
        background-color: transparent !important;
    }}

    .stTabs [data-baseweb="tab-list"] {{
        gap: 0.5rem;
        background-color: transparent !important;
    }}

    .stTabs [data-baseweb="tab"] {{
        background-color: {secondary_bg} !important;
        color: {text_color} !important;
        border: 1px solid {user_msg_border} !important;
        border-radius: 0.25rem !important;
        padding: 0.5rem 1rem !important;
    }}

    .stTabs [aria-selected="true"] {{
        background-color: {user_msg_border} !important;
        color: {text_color} !important;
    }}

    .stTabs [data-baseweb="tab-panel"] {{
        background-color: {bg_color} !important;
        padding: 1rem !important;
    }}
</style>
""", unsafe_allow_html=True)

# Initialize AI handlers (will be recreated when API keys change)
if 'ai_manager' not in st.session_state:
    st.session_state.ai_manager = AIModelManager()
if 'image_handler' not in st.session_state:
    st.session_state.image_handler = ImageHandler()
if 'voice_handler' not in st.session_state:
    st.session_state.voice_handler = VoiceHandler()

# Header
st.markdown('<h1 class="main-header">🤖 OmniMind AI Chatbot</h1>', unsafe_allow_html=True)
st.markdown('<p style="text-align: center; color: #666;">Multi-Model AI Assistant with Text, Image & Voice Capabilities</p>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.header("⚙️ Settings")

    # Theme toggle
    st.subheader("🎨 Theme")
    theme_col1, theme_col2 = st.columns(2)
    with theme_col1:
        if st.button("☀️ Light", use_container_width=True, type="primary" if st.session_state.theme == "Light" else "secondary"):
            st.session_state.theme = "Light"
            st.rerun()
    with theme_col2:
        if st.button("🌙 Dark", use_container_width=True, type="primary" if st.session_state.theme == "Dark" else "secondary"):
            st.session_state.theme = "Dark"
            st.rerun()

    st.write("")  # Spacer

    # API Keys Configuration
    st.subheader("🔑 API Keys")
    with st.expander("Configure API Keys", expanded=False):
        openai_key_input = st.text_input(
            "OpenAI API Key",
            value=st.session_state.openai_key,
            type="password",
            help="Enter your OpenAI API key for GPT-4 and DALL-E 3"
        )

        gemini_key_input = st.text_input(
            "Gemini API Key",
            value=st.session_state.gemini_key,
            type="password",
            help="Enter your Google Gemini API key"
        )

        groq_key_input = st.text_input(
            "Groq API Key",
            value=st.session_state.groq_key,
            type="password",
            help="Enter your Groq API key for Llama models"
        )

        if st.button("💾 Save API Keys", use_container_width=True):
            # Update session state
            st.session_state.openai_key = openai_key_input
            st.session_state.gemini_key = gemini_key_input
            st.session_state.groq_key = groq_key_input

            # Update environment variables
            os.environ['OPENAI_API_KEY'] = openai_key_input
            os.environ['GEMINI_API_KEY'] = gemini_key_input
            os.environ['GROQ_API_KEY'] = groq_key_input

            # Reinitialize AI handlers with new keys
            st.session_state.ai_manager = AIModelManager()
            st.session_state.image_handler = ImageHandler()

            st.success("✅ API Keys saved successfully!")

    st.write("")  # Spacer

    # Mode selection
    mode = st.selectbox(
        "Select Mode",
        ["💬 Text Chat", "🎨 Image Generation", "🖼️ Image Q&A", "🎤 Voice Input"],
        key="mode_selector"
    )

    st.write("")  # Spacer

    # Model selection based on mode
    if mode == "💬 Text Chat":
        st.subheader("Text Model")
        text_model = st.selectbox(
            "Choose AI Model",
            ["OpenAI GPT-4", "Google Gemini Pro", "Groq Llama"],
            key="text_model"
        )
    elif mode == "🎨 Image Generation":
        st.subheader("Image Model")
        image_model = st.selectbox(
            "Choose Image Model",
            ["DALL-E 3", "Stable Diffusion"],
            key="image_model"
        )
    elif mode == "🖼️ Image Q&A":
        st.subheader("Vision Model")
        vision_model = st.selectbox(
            "Choose Vision Model",
            ["GPT-4 Vision", "Gemini Pro Vision"],
            key="vision_model"
        )
    elif mode == "🎤 Voice Input":
        st.subheader("Voice + Text Model")
        voice_model = st.selectbox(
            "Choose AI Model",
            ["OpenAI GPT-4", "Google Gemini Pro", "Groq Llama"],
            key="voice_model"
        )

    st.write("")  # Spacer

    # Additional options
    st.subheader("💡 Options")
    temperature = st.slider("Temperature", 0.0, 2.0, 0.7, 0.1)
    max_tokens = st.slider("Max Tokens", 100, 4000, 1000, 100)

    st.write("")  # Spacer

    # Chat history management
    st.subheader("💾 Chat Management", help="💡 Your chat history persists when switching models or themes!")

    if st.button("🗑️ Clear Chat History"):
        if len(st.session_state.chat_history) == 0:
            st.session_state.show_no_history_msg = True
        else:
            st.session_state.chat_history = []
            st.session_state.show_no_history_msg = False
        st.rerun()

    if st.button("📥 Download Chat Log"):
        if st.session_state.chat_history:
            chat_log = "\n\n".join([
                f"{msg['role'].upper()}: {msg['content']}"
                for msg in st.session_state.chat_history
            ])
            st.download_button(
                label="Download TXT",
                data=chat_log,
                file_name=f"chat_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain"
            )

# Top info panels - Quick Guide and Features side by side
info_col1, info_col2 = st.columns(2)

with info_col1:
    st.subheader("ℹ️ Quick Guide")

    # Create tabs for different guide sections
    tab1, tab2, tab3, tab4 = st.tabs(["💬 Text Chat", "🎨 Image Generation", "🖼️ Image Q&A", "🎤 Voice Input"])

    with tab1:
        st.markdown("""
        **How to use Text Chat:**
        - Select your preferred AI model
        - Type your question or prompt
        - Adjust temperature for creativity
        - View responses in real-time
        """)

    with tab2:
        st.markdown("""
        **How to generate images:**
        - Describe the image you want
        - Choose size and quality
        - Generate stunning AI art
        - Download generated images
        """)

    with tab3:
        st.markdown("""
        **How to analyze images:**
        - Upload any image (PNG/JPG)
        - Ask questions about it
        - Get detailed analysis
        - Supports object detection
        """)

    with tab4:
        st.markdown("""
        **How to use voice input:**
        - Click to start recording
        - Speak your question
        - Review transcription
        - Get AI response
        """)

with info_col2:
    st.subheader("🚀 Features")
    st.info("""
    **Capabilities:**
    - Multiple AI models
    - Text & Image generation
    - Voice input support
    - Visual Q&A
    - Persistent chat history
    - Switch models anytime
    - Theme customization
    - Download logs
    """)

# Chat history display
if st.session_state.chat_history:
    st.subheader("💬 Conversation")
    for message in st.session_state.chat_history:
        css_class = "user-message" if message['role'] == 'user' else "assistant-message"
        model_info = message.get('model', 'Unknown')

        st.markdown(f"""
        <div class="chat-message {css_class}">
            <span class="model-badge" style="background-color: {'#2196f3' if message['role'] == 'user' else '#9c27b0'}; color: white;">
                {message['role'].upper()} {f'• {model_info}' if message['role'] == 'assistant' else ''}
            </span>
            <div style="margin-top: 0.5rem;">{message['content']}</div>
        </div>
        """, unsafe_allow_html=True)

        # Display images if present
        if 'image' in message:
            st.image(message['image'], use_container_width=True)

# Display warning if trying to clear empty history
if st.session_state.show_no_history_msg:
    st.warning("⚠️ There is no chat history to clear!")
    st.session_state.show_no_history_msg = False

# Mode-specific interfaces
if mode == "💬 Text Chat":
    st.subheader("💬 Text Chat Interface")

    # Input and button in same row
    col1, col2 = st.columns([5, 1])
    with col1:
        user_input = st.text_area("Enter your message:", height=100, key="text_input")
    with col2:
        st.write("")  # Spacer for alignment
        st.write("")
        send_button = st.button("🚀 Send", use_container_width=True, type="primary")

    if send_button and user_input:
        with st.spinner(f"🤔 {text_model} is generating response..."):
            try:
                # Add user message to history
                st.session_state.chat_history.append({
                    'role': 'user',
                    'content': user_input
                })

                # Get response from selected model
                response = st.session_state.ai_manager.get_text_response(
                    text_model,
                    user_input,
                    temperature=temperature,
                    max_tokens=max_tokens
                )

                # Add assistant response to history with model info
                st.session_state.chat_history.append({
                    'role': 'assistant',
                    'content': response,
                    'model': text_model
                })

                st.rerun()

            except Exception as e:
                st.error(f"❌ Error: {str(e)}")

elif mode == "🎨 Image Generation":
    st.subheader("🎨 Image Generation Interface")
    prompt = st.text_area("Describe the image you want to generate:", height=100, key="image_prompt")

    col1, col2 = st.columns([1, 1])
    with col1:
        image_size = st.selectbox("Image Size", ["1024x1024", "1792x1024", "1024x1792"])
    with col2:
        image_quality = st.selectbox("Quality", ["standard", "hd"])

    if st.button("🎨 Generate Image", use_container_width=True):
        if prompt:
            with st.spinner(f"🎨 Generating image with {image_model}..."):
                try:
                    image_url = st.session_state.image_handler.generate_image(
                        image_model,
                        prompt,
                        size=image_size,
                        quality=image_quality
                    )

                    st.session_state.chat_history.append({
                        'role': 'user',
                        'content': f"Generate image: {prompt}"
                    })

                    st.session_state.chat_history.append({
                        'role': 'assistant',
                        'content': f"Generated image with {image_model}",
                        'model': image_model,
                        'image': image_url
                    })

                    st.rerun()

                except Exception as e:
                    st.error(f"❌ Error generating image: {str(e)}")
        else:
            st.warning("⚠️ Please enter a prompt first!")

elif mode == "🖼️ Image Q&A":
    st.subheader("🖼️ Image Question & Answer")

    uploaded_file = st.file_uploader("Upload an image", type=['png', 'jpg', 'jpeg'], key="image_upload")

    if uploaded_file:
        st.image(uploaded_file, caption="Uploaded Image", use_container_width=True)

        question = st.text_area("Ask a question about this image:", height=100, key="image_question")

        if st.button("🔍 Analyze Image", use_container_width=True):
            if question:
                with st.spinner(f"🔍 Analyzing image with {vision_model}..."):
                    try:
                        response = st.session_state.image_handler.analyze_image(
                            vision_model,
                            uploaded_file,
                            question,
                            temperature=temperature
                        )

                        st.session_state.chat_history.append({
                            'role': 'user',
                            'content': f"Question about image: {question}",
                            'image': uploaded_file
                        })

                        st.session_state.chat_history.append({
                            'role': 'assistant',
                            'content': response,
                            'model': vision_model
                        })

                        st.rerun()

                    except Exception as e:
                        st.error(f"❌ Error analyzing image: {str(e)}")
            else:
                st.warning("⚠️ Please ask a question about the image!")

elif mode == "🎤 Voice Input":
    st.subheader("🎤 Voice Input Interface")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("🎤 Start Recording", use_container_width=True, type="primary"):
            with st.spinner("🎤 Listening..."):
                try:
                    transcribed_text = st.session_state.voice_handler.record_and_transcribe()
                    st.session_state.transcribed_text = transcribed_text
                    st.success(f"✅ Transcribed: {transcribed_text}")
                except Exception as e:
                    st.error(f"❌ Error recording: {str(e)}")

    # Display transcribed text
    if 'transcribed_text' in st.session_state:
        voice_input = st.text_area(
            "Transcribed text (edit if needed):",
            value=st.session_state.transcribed_text,
            height=100,
            key="voice_text"
        )

        if st.button("🚀 Send Voice Message", use_container_width=True):
            with st.spinner(f"🤔 {voice_model} is generating response..."):
                try:
                    st.session_state.chat_history.append({
                        'role': 'user',
                        'content': f"🎤 {voice_input}"
                    })

                    response = st.session_state.ai_manager.get_text_response(
                        voice_model,
                        voice_input,
                        temperature=temperature,
                        max_tokens=max_tokens
                    )

                    st.session_state.chat_history.append({
                        'role': 'assistant',
                        'content': response,
                        'model': voice_model
                    })

                    del st.session_state.transcribed_text
                    st.rerun()

                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")

# Footer
st.markdown("""
<div style="text-align: center; color: #666; padding: 2rem 0 1rem 0;">
    <p>Built with ❤️ using Streamlit | Powered by OpenAI, Google Gemini & Groq</p>
</div>
""", unsafe_allow_html=True)
