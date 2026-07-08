"""
Ollama LLM integration service.
Provides a client to interact with a locally-running Ollama instance.
Falls back to rule-based analysis when Ollama is unavailable.
"""

import json
import requests
from config import OLLAMA_BASE_URL, OLLAMA_MODEL, OLLAMA_TIMEOUT


class OllamaClient:
    """Wrapper around the Ollama REST API."""

    def __init__(self, base_url=None, model=None, timeout=None):
        self.base_url = (base_url or OLLAMA_BASE_URL).rstrip("/")
        self.model = model or OLLAMA_MODEL
        self.timeout = timeout or OLLAMA_TIMEOUT

    # ------------------------------------------------------------------
    # Health
    # ------------------------------------------------------------------
    def is_available(self) -> bool:
        """Return True if Ollama is reachable."""
        try:
            r = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return r.status_code == 200
        except Exception:
            return False

    def list_models(self) -> list:
        """Return the list of locally-available model names."""
        try:
            r = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if r.status_code == 200:
                data = r.json()
                return [m["name"] for m in data.get("models", [])]
        except Exception:
            pass
        return []

    # ------------------------------------------------------------------
    # Generation
    # ------------------------------------------------------------------
    def generate(self, prompt: str, system_prompt: str = "") -> dict:
        """Send a prompt to Ollama and return the full response including metrics."""
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "num_predict": 800,    # Provide enough tokens for full JSON response
                "temperature": 0.1,    # Lowered for higher accuracy and consistency
            },
        }
        if system_prompt:
            payload["system"] = system_prompt

        try:
            r = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=self.timeout,
            )
            r.raise_for_status()
            data = r.json()
            return {
                "response": data.get("response", ""),
                "_performance": {
                    "total_duration": data.get("total_duration"),
                    "load_duration": data.get("load_duration"),
                    "prompt_eval_count": data.get("prompt_eval_count"),
                    "prompt_eval_duration": data.get("prompt_eval_duration"),
                    "eval_count": data.get("eval_count"),
                    "eval_duration": data.get("eval_duration"),
                }
            }
        except requests.exceptions.ConnectionError:
            raise OllamaUnavailableError("Cannot connect to Ollama.")
        except requests.exceptions.Timeout:
            raise OllamaUnavailableError("Ollama request timed out.")
        except Exception as e:
            raise OllamaUnavailableError(f"Ollama error: {e}")

    def generate_json(self, prompt: str, system_prompt: str = "") -> dict:
        """Generate a response, parse as JSON, and include performance metrics."""
        result = self.generate(prompt, system_prompt)
        raw = result["response"].strip()
        performance = result["_performance"]

        # Try to extract JSON from the response
        # Find JSON block if wrapped in markdown code fences
        if "```json" in raw:
            raw = raw.split("```json")[1].split("```")[0].strip()
        elif "```" in raw:
            raw = raw.split("```")[1].split("```")[0].strip()
        
        # Find first { and last }
        start = raw.find("{")
        end = raw.rfind("}")
        if start != -1 and end != -1:
            raw = raw[start : end + 1]  # type: ignore

        try:
            parsed = json.loads(raw)
            if isinstance(parsed, dict):
                parsed["_performance"] = performance
            return parsed
        except json.JSONDecodeError:
            return {
                "raw_response": raw, 
                "parse_error": True,
                "_performance": performance
            }


class OllamaUnavailableError(Exception):
    """Raised when Ollama cannot be reached."""
    pass


# Module-level singleton
ollama_client = OllamaClient()
