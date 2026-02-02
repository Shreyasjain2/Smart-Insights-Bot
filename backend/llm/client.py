"""
LLM client for Groq API
"""
import json
import time
import re
from typing import Dict, Any, Optional
from collections import deque
from threading import Lock

try:
    from groq import Groq
except ImportError:
    Groq = None

from backend.config import settings


class LLMClient:
    """Client for LLM API calls with rate limiting and token tracking using Groq"""
    
    def __init__(self):
        self.client = None
        self.rate_limit_lock = Lock()
        self.request_times = deque()  # Track request times for rate limiting
        self.total_tokens_generated = 0  # Track total tokens
        self.cooldown_until = 0  # Timestamp when cooldown ends
        
        # Use Groq instead of OpenAI
        if Groq and settings.llm_api_key:
                client_kwargs = {"api_key": settings.llm_api_key}
                
                # FIX: Only set base_url if it's different from the default
                # And ensure it doesn't include /chat/completions
                if hasattr(settings, 'llm_base_url') and settings.llm_base_url:
                    # If your settings has the full URL, strip the end part
                    clean_url = settings.llm_base_url.split('/chat/completions')[0]
                    client_kwargs["base_url"] = clean_url
                
                self.client = Groq(**client_kwargs)
    
    def _check_rate_limit(self):
        """Check and enforce rate limit per minute"""
        with self.rate_limit_lock:
            current_time = time.time()
            
            while self.request_times and current_time - self.request_times[0] > 60:
                self.request_times.popleft()
            
            if len(self.request_times) >= settings.llm_rate_limit_per_minute:
                wait_time = 60 - (current_time - self.request_times[0]) + 1
                if wait_time > 0:
                    print(f"Rate limit reached. Waiting {wait_time:.2f} seconds...")
                    time.sleep(wait_time)
                    current_time = time.time()
                    while self.request_times and current_time - self.request_times[0] > 60:
                        self.request_times.popleft()
            
            self.request_times.append(time.time())
    
    def _check_token_cooldown(self):
        """Check if we need to wait due to token limit"""
        current_time = time.time()
        
        if current_time >= self.cooldown_until and self.cooldown_until > 0:
            with self.rate_limit_lock:
                self.total_tokens_generated = 0
                self.cooldown_until = 0
                print("Token cooldown period ended. Resetting token counter.")
        
        if self.total_tokens_generated >= settings.llm_token_limit_before_cooldown:
            if current_time < self.cooldown_until:
                wait_time = self.cooldown_until - current_time
                print(f"Token limit reached. Cooldown active. Waiting {wait_time:.2f} seconds...")
                time.sleep(wait_time)
            else:
                with self.rate_limit_lock:
                    self.cooldown_until = current_time + settings.llm_cooldown_seconds
                print(f"Token limit reached ({self.total_tokens_generated} tokens). Starting {settings.llm_cooldown_seconds}s cooldown...")
                time.sleep(settings.llm_cooldown_seconds)
                with self.rate_limit_lock:
                    self.total_tokens_generated = 0
                    self.cooldown_until = 0
    
    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        response_format: Optional[Dict[str, Any]] = None
    ) -> str:
        """Generate text using Groq with rate limiting and token tracking"""
        self._check_rate_limit()
        self._check_token_cooldown()
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        # Ensure model is defined in settings (e.g., 'llama-3.3-70b-versatile')
        kwargs = {
            "model": settings.llm_model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        if response_format:
            kwargs["response_format"] = response_format
        
        if not self.client:
            return self._mock_response(prompt)
        
        try:
            # Calling Groq chat completion
            response = self.client.chat.completions.create(**kwargs)
            content = response.choices[0].message.content
            
            # Track tokens generated using Groq's usage object
            if hasattr(response, 'usage') and response.usage:
                # Groq also uses 'completion_tokens'
                tokens_generated = getattr(response.usage, 'completion_tokens', 0) or 0
                if tokens_generated > 0:
                    with self.rate_limit_lock:
                        self.total_tokens_generated += tokens_generated
                    print(f"Generated {tokens_generated} tokens (Total: {self.total_tokens_generated}/{settings.llm_token_limit_before_cooldown})")
            
            return content
        except Exception as e:
            err_msg = str(e).lower()
            # Handle rate limit errors (Groq often returns 429 for rate limits)
            if "rate_limit_reached" in err_msg or "429" in err_msg:
                print("Groq rate limit hit. Waiting 60 seconds...")
                time.sleep(60)
                return self.generate(prompt, system_prompt, temperature, max_tokens, response_format)
            
            if "api_key" in err_msg or "authentication" in err_msg:
                return self._mock_response(prompt)
            raise
    
    def generate_json(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        schema: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Generate JSON response from Groq"""
        response_format = None
        if schema:
            # Groq supports JSON mode similar to OpenAI
            response_format = {"type": "json_object"}
        
        response = self.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            response_format=response_format
        )
        
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            raise ValueError(f"Could not parse JSON from response: {response}")
    
    def _mock_response(self, prompt: str) -> str:
        """Mock response when Groq is not configured"""
        return json.dumps({
            "message": "Groq API not configured. Please set LLM_API_KEY in .env file.",
            "mock": True
        })