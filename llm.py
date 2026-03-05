"""
LLM integration for multi-agent system
Supports OpenAI, Anthropic, and Ollama APIs
"""

from typing import Optional
import json
import requests
from config import (
    LLM_PROVIDER, LLM_MODEL, OPENAI_API_KEY, ANTHROPIC_API_KEY,
    OLLAMA_BASE_URL, OLLAMA_MODEL
)
from rich.console import Console

console = Console()


class LLMClient:
    """Unified LLM client supporting multiple providers"""
    
    def __init__(self, provider: str = LLM_PROVIDER, model: str = LLM_MODEL):
        self.provider = provider
        self.model = model
        
        if provider == "openai":
            try:
                import openai
                openai.api_key = OPENAI_API_KEY
                self.client = openai.OpenAI(api_key=OPENAI_API_KEY)
            except ImportError:
                console.print("[red]OpenAI library not installed[/red]")
                raise
        elif provider == "anthropic":
            try:
                import anthropic
                self.client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
            except ImportError:
                console.print("[red]Anthropic library not installed[/red]")
                raise
        elif provider == "ollama":
            # Ollama client - verify connection to local server
            self.base_url = OLLAMA_BASE_URL
            self.model = OLLAMA_MODEL
            try:
                response = requests.get(f"{self.base_url}/api/tags", timeout=5)
                if response.status_code != 200:
                    raise ConnectionError(f"Ollama server returned status {response.status_code}")
                console.print(f"[green]Connected to Ollama at {self.base_url}[/green]")
            except requests.exceptions.ConnectionError:
                console.print(f"[red]Failed to connect to Ollama at {self.base_url}[/red]")
                console.print("[yellow]Make sure Ollama is running: ollama serve[/yellow]")
                raise
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")

    def generate(self, messages: list, temperature: float = 0.7, max_tokens: int = 4096) -> str:
        """Generate response from LLM"""
        try:
            if self.provider == "openai":
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                return response.choices[0].message.content
            
            elif self.provider == "anthropic":
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=max_tokens,
                    messages=messages,
                )
                return response.content[0].text
            
            elif self.provider == "ollama":
                # Convert messages to Ollama format
                prompt = ""
                for msg in messages:
                    role = msg.get("role", "user")
                    content = msg.get("content", "")
                    prompt += f"{role}: {content}\n"
                
                response = requests.post(
                    f"{self.base_url}/api/generate",
                    json={
                        "model": self.model,
                        "prompt": prompt,
                        "temperature": temperature,
                        "stream": False,
                    },
                    timeout=300
                )
                response.raise_for_status()
                result = response.json()
                return result.get("response", "").strip()
        except Exception as e:
            console.print(f"[red]LLM Error: {e}[/red]")
            return ""

    def generate_json(self, messages: list, schema: Optional[dict] = None, 
                     temperature: float = 0.7, max_tokens: int = 4096) -> dict:
        """Generate structured JSON response"""
        try:
            system_msg = "You must respond with valid JSON only, no markdown formatting, no extra text."
            if schema:
                system_msg += f"\nSchema: {json.dumps(schema)}"
            
            if messages and "system" not in messages[0]:
                messages = [{"role": "system", "content": system_msg}] + messages
            
            response = self.generate(messages, temperature=temperature, max_tokens=max_tokens)
            
            # Try to extract JSON from response
            try:
                return json.loads(response)
            except json.JSONDecodeError:
                # Try to find JSON block
                import re
                json_match = re.search(r'\{.*\}', response, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())
                raise ValueError("No valid JSON in response")
        except Exception as e:
            console.print(f"[red]JSON Generation Error: {e}[/red]")
            return {}
