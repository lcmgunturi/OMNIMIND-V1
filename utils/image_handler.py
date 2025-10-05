import os
import openai
import google.generativeai as genai
from PIL import Image
import base64
from io import BytesIO
import requests

class ImageHandler:
    """Handles image generation and analysis"""

    def __init__(self):
        # Initialize API clients
        self.openai_client = None
        self.gemini_vision_model = None

        # Setup OpenAI
        openai_key = os.getenv('OPENAI_API_KEY')
        if openai_key:
            self.openai_client = openai.OpenAI(api_key=openai_key)

        # Setup Gemini Vision
        gemini_key = os.getenv('GEMINI_API_KEY')
        if gemini_key:
            genai.configure(api_key=gemini_key)
            self.gemini_vision_model = genai.GenerativeModel('gemini-1.5-pro')

    def generate_image(
        self,
        model_name: str,
        prompt: str,
        size: str = "1024x1024",
        quality: str = "standard"
    ) -> str:
        """Generate image using selected model"""

        try:
            if "DALL-E" in model_name or "OpenAI" in model_name:
                return self._generate_dalle_image(prompt, size, quality)
            elif "Stable Diffusion" in model_name:
                # Placeholder for Stable Diffusion - would need additional API
                raise NotImplementedError("Stable Diffusion integration coming soon!")
            else:
                raise ValueError(f"Unknown image model: {model_name}")

        except Exception as e:
            raise Exception(f"Error generating image: {str(e)}")

    def _generate_dalle_image(
        self,
        prompt: str,
        size: str,
        quality: str
    ) -> str:
        """Generate image using DALL-E 3"""
        if not self.openai_client:
            raise Exception("OpenAI API key not configured")

        response = self.openai_client.images.generate(
            model="dall-e-3",
            prompt=prompt,
            size=size,
            quality=quality,
            n=1
        )

        return response.data[0].url

    def analyze_image(
        self,
        model_name: str,
        image_file,
        question: str,
        temperature: float = 0.7
    ) -> str:
        """Analyze image and answer questions about it"""

        try:
            if "GPT-4" in model_name or "OpenAI" in model_name:
                return self._analyze_with_gpt4_vision(image_file, question, temperature)
            elif "Gemini" in model_name:
                return self._analyze_with_gemini_vision(image_file, question, temperature)
            else:
                raise ValueError(f"Unknown vision model: {model_name}")

        except Exception as e:
            raise Exception(f"Error analyzing image: {str(e)}")

    def _analyze_with_gpt4_vision(
        self,
        image_file,
        question: str,
        temperature: float
    ) -> str:
        """Analyze image using GPT-4 Vision"""
        if not self.openai_client:
            raise Exception("OpenAI API key not configured")

        # Read and encode image
        image_bytes = image_file.read()
        image_file.seek(0)  # Reset file pointer

        base64_image = base64.b64encode(image_bytes).decode('utf-8')

        response = self.openai_client.chat.completions.create(
            model="gpt-4-turbo",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": question
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{base64_image}"
                            }
                        }
                    ]
                }
            ],
            temperature=temperature,
            max_tokens=1000
        )

        return response.choices[0].message.content

    def _analyze_with_gemini_vision(
        self,
        image_file,
        question: str,
        temperature: float
    ) -> str:
        """Analyze image using Gemini Pro Vision"""
        if not self.gemini_vision_model:
            raise Exception("Gemini API key not configured")

        # Load image
        image = Image.open(image_file)
        image_file.seek(0)  # Reset file pointer

        generation_config = genai.types.GenerationConfig(
            temperature=temperature,
            max_output_tokens=1000
        )

        response = self.gemini_vision_model.generate_content(
            [question, image],
            generation_config=generation_config
        )

        return response.text
