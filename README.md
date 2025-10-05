# OmniMind V1 - Multi-Modal AI Assistant

A powerful Streamlit-based AI chatbot that provides multiple interaction modes for enhanced productivity.

## Features

### 💬 Text Chat
- **Multiple AI Models**: Choose from GPT-4, Gemini Pro, or Groq Llama
- **Adjustable Parameters**: Control temperature (0.0-2.0) and max tokens (100-4000)
- **Persistent History**: Chat history survives model and theme switches
- **Export Capability**: Download conversation logs as text files

### 🎨 Image Generation
- **DALL-E 3**: OpenAI's latest image generation model
- **Stable Diffusion XL**: High-quality open-source alternative
- **Quality Control**: Adjustable quality settings and sizes

### 🖼️ Image Q&A
- **Vision Models**: GPT-4 Vision and Gemini Pro Vision
- **Image Upload**: Analyze PNG, JPG, JPEG, and WEBP formats
- **Contextual Understanding**: Ask questions about uploaded images

### 🎤 Voice Input
- **Speech-to-Text**: Record audio and get AI transcription
- **Voice Chat**: Automatically processes transcribed text through AI
- **Format Support**: Works with modern audio recording formats

## Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd OMNIMIND_V1
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
streamlit run app.py
```

## Configuration

### API Keys
Configure your API keys in the sidebar:
- **OpenAI API Key**: For GPT-4, DALL-E 3, and Whisper
- **Google Gemini API Key**: For Gemini Pro models
- **Groq API Key**: For Groq Llama models

### Theme
Choose between Light and Dark modes from the sidebar.

## Project Structure

```
OMNIMIND_V1/
├── app.py                      # Main Streamlit application
├── utils/
│   ├── __init__.py            # Package initialization
│   ├── ai_models.py           # AIModelManager for text generation
│   ├── image_handler.py       # ImageHandler for image ops
│   └── voice_handler.py       # VoiceHandler for audio processing
├── requirements.txt           # Python dependencies
├── .gitignore                # Git ignore patterns
└── README.md                 # This file
```

## Usage

1. **Start the app**: `streamlit run app.py`
2. **Configure API keys**: Enter your keys in the sidebar
3. **Select a mode**: Choose from Text Chat, Image Generation, Image Q&A, or Voice Input
4. **Pick a model**: Select appropriate model for your task
5. **Interact**: Start chatting, generating images, or analyzing content

## Technical Details

- **Framework**: Streamlit
- **AI Providers**: OpenAI, Google Gemini, Groq
- **Architecture**: Modular design with separate handlers for different capabilities
- **State Management**: Streamlit session state for persistence
- **UI/UX**: Responsive theme system with comprehensive styling

## Version

**OMNIMIND_V1** - Initial Release

## License

[Specify your license here]

## Contributing

[Add contribution guidelines if applicable]

## Support

[Add support information if applicable]
