"""AeroMind — llama.cpp Engine with Runtime Settings"""

import sys
from llama_cpp import Llama
import os
import threading


class MistralEngine:
    def __init__(self, model_path=None, settings=None):
        self.settings = settings or {}

        # Try multiple paths to find model
        if model_path is None:
            possible_paths = [
                # PyInstaller bundle path
                os.path.join(os.path.dirname(sys.executable), "models"),
                # Current working directory
                os.path.join(os.getcwd(), "models"),
                # Script directory (goes up two levels from engine/ to src/)
                os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "models"),
                # Absolute dev paths
                r"D:\AEROMIND\src\models",
                r"D:\AEROMIND\dist\models",
            ]

            models_dir = None
            for path in possible_paths:
                if os.path.exists(path):
                    ggufs = [f for f in os.listdir(path) if f.endswith('.gguf')]
                    if ggufs:
                        models_dir = path
                        print(f"Found model in: {path}")
                        break

            if not models_dir:
                print("Searched paths:")
                for p in possible_paths:
                    print(f"  - {p} (exists: {os.path.exists(p)})")
                raise FileNotFoundError("No .gguf model found in any search path")

            ggufs = [f for f in os.listdir(models_dir) if f.endswith('.gguf')]
            model_path = os.path.join(models_dir, ggufs[0])

        print(f"Loading {os.path.basename(model_path)}...")
        print("This takes 10-30 seconds on first run...")
        
        # Get context from settings or default
        n_ctx = self.settings.get("context_memory", 2048)
        
        self.stop_flag = threading.Event()
        
        self.llm = Llama(
            model_path=model_path,
            n_ctx=n_ctx,
            n_threads=self.settings.get("cpu_threads", 4),
            n_batch=512,
            verbose=False,
            use_mmap=False,
            use_mlock=False
        )
        
        print("✓ Model loaded. Ready.")
    
    def stop(self):
        self.stop_flag.set()
    
    def reset_stop(self):
        self.stop_flag.clear()
    
    def chat_stream(self, message, max_tokens=None, temperature=None, system_prompt=None):
        """Stream with live settings from UI"""
        
        # Use provided values or fall back to settings
        max_tok = max_tokens or self.settings.get("max_tokens", 512)
        temp = temperature or self.settings.get("temperature", 0.7)
        sys_prompt = system_prompt or self.settings.get("system_prompt", "")
        
        # Build prompt with system prompt if exists
        if sys_prompt:
            prompt = f"<s>[INST] {sys_prompt} [/INST]</s>[INST] {message} [/INST]"
        else:
            prompt = f"<s>[INST] {message} [/INST]"
        
        stream = self.llm(
            prompt,
            max_tokens=max_tok,
            temperature=temp,
            top_p=0.9,
            repeat_penalty=1.1,
            stop=["</s>", "[INST]"],
            stream=True
        )
        
        full_response = ""
        
        for token in stream:
            if self.stop_flag.is_set():
                yield (full_response, True)
                return
            
            chunk = token['choices'][0]['text']
            full_response += chunk
            yield (full_response, False)
        
        yield (full_response, True)
    
    def chat_sync(self, message, **kwargs):
        result = ""
        for text, done in self.chat_stream(message, **kwargs):
            result = text
            if done:
                break
        return result