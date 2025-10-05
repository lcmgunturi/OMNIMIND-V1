import os
import openai
import google.generativeai as genai
from groq import Groq
from typing import Optional

class AIModelManager:
    """Manages interactions with multiple AI models"""

    def __init__(self):
        # Initialize API clients
        self.openai_client = None
        self.gemini_model = None
        self.groq_client = None

        # Setup OpenAI
        openai_key = os.getenv('OPENAI_API_KEY')
        if openai_key:
            self.openai_client = openai.OpenAI(api_key=openai_key)

        # Setup Gemini
        gemini_key = os.getenv('GEMINI_API_KEY')
        if gemini_key:
            genai.configure(api_key=gemini_key)
            self.gemini_model = genai.GenerativeModel('gemini-pro')

        # Setup Groq
        groq_key = os.getenv('GROQ_API_KEY')
        if groq_key:
            self.groq_client = Groq(api_key=groq_key)

    def get_text_response(
        self,
        model_name: str,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1000
    ) -> str:
        """Get text response from selected AI model"""

        try:
            if "OpenAI" in model_name or "GPT" in model_name:
                return self._get_openai_response(prompt, temperature, max_tokens)
            elif "Gemini" in model_name or "Google" in model_name:
                return self._get_gemini_response(prompt, temperature, max_tokens)
            elif "Groq" in model_name or "Llama" in model_name:
                return self._get_groq_response(prompt, temperature, max_tokens)
            else:
                raise ValueError(f"Unknown model: {model_name}")

        except Exception as e:
            raise Exception(f"Error getting response from {model_name}: {str(e)}")

    def _get_openai_response(
        self,
        prompt: str,
        temperature: float,
        max_tokens: int
    ) -> str:
        """Get response from OpenAI GPT-4"""
        if not self.openai_client:
            raise Exception("OpenAI API key not configured")

        response = self.openai_client.chat.completions.create(
            model="gpt-4-turbo-preview",
            messages=[
                {"role": "system", "content": "You are a helpful AI assistant."},
                {"role": "user", "content": prompt}
            ],
            temperature=temperature,
            max_tokens=max_tokens
        )

        return response.choices[0].message.content

    def _get_gemini_response(
        self,
        prompt: str,
        temperature: float,
        max_tokens: int
    ) -> str:
        """Get response from Google Gemini Pro"""
        if not self.gemini_model:
            raise Exception("Gemini API key not configured")

        generation_config = genai.types.GenerationConfig(
            temperature=temperature,
            max_output_tokens=max_tokens
        )

        response = self.gemini_model.generate_content(
            prompt,
            generation_config=generation_config
        )

        return response.text

    def _get_groq_response(
        self,
        prompt: str,
        temperature: float,
        max_tokens: int
    ) -> str:
        """Get response from Groq Llama"""
        if not self.groq_client:
            raise Exception("Groq API key not configured")

        chat_completion = self.groq_client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are a helpful AI assistant."},
                {"role": "user", "content": prompt}
            ],
            model="llama-3.1-70b-versatile",
            temperature=temperature,
            max_tokens=max_tokens
        )

        return chat_completion.choices[0].message.content
