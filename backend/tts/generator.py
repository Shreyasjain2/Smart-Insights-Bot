import torch
import torchaudio as ta
from pathlib import Path
from typing import List, Dict, Any
from backend.config import settings

# Attempt to import Chatterbox - assumes the library is in your environment
try:
    from chatterbox import ChatterboxTTS
except ImportError:
    print("Error: Chatterbox library not found. Please install it to use this generator.")

class TTSGenerator:
    """Generates audio from text using local ChatterboxTTS model"""
    
    def __init__(self):
        self.device = getattr(settings, 'tts_device', 'cpu')
        self.model = None
        self._initialize_model()
    
    def _initialize_model(self):
        """Loads the model into memory/device"""
        try:
            print(f"Initializing ChatterboxTTS on {self.device}...")
            self.model = ChatterboxTTS.from_pretrained(device=self.device)
            print("ChatterboxTTS model loaded successfully.")
        except Exception as e:
            print(f"Warning: Chatterbox initialization failed: {e}")
            self.model = None

    def generate_audio(
        self,
        text: str,
        output_path: Path,
    ) -> bool:
        """
        Generate audio file from text using local Chatterbox model
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        if not text or not text.strip():
            return self._generate_fallback_audio(text, output_path)
        
        if not self.model:
            print("Chatterbox model not initialized, using fallback.")
            return self._generate_fallback_audio(text, output_path)
        
        try:
            # Check if a custom audio prompt (voice cloning) is configured
            audio_prompt = getattr(settings, 'tts_audio_prompt_path', None)
            
            # Generate the waveform
            # Chatterbox returns a torch tensor (wav)
            if audio_prompt and Path(audio_prompt).exists():
                wav = self.model.generate(text, audio_prompt_path=audio_prompt)
            else:
                wav = self.model.generate(text)
            
            # Save using torchaudio
            ta.save(str(output_path), wav, self.model.sr)
            return True
                    
        except Exception as e:
            print(f"Chatterbox local generation failed: {e}")
            return self._generate_fallback_audio(text, output_path)

    def _generate_fallback_audio(self, text: str, output_path: Path) -> bool:
        """Simple silence fallback using wave"""
        try:
            import wave
            duration = max(2.0, len(text) * 0.1)
            sample_rate = 24000
            num_samples = int(duration * sample_rate)
            silence = b'\x00' * (num_samples * 2) 
            
            with wave.open(str(output_path), "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sample_rate)
                wf.writeframes(silence)
            return True
        except Exception as e:
            print(f"Fallback generation failed: {e}")
            return False

    def generate_all_audio(self, explanations: List[Dict[str, Any]], output_dir: Path) -> List[Dict[str, Any]]:
        audio_files = []
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        for i, explanation in enumerate(explanations):
            chart_id = explanation.get('chart_id', f'chart_{i}')
            text = explanation.get('explanation', '')
            audio_path = output_dir / f"{chart_id}.wav"
            
            success = self.generate_audio(text, audio_path)
            
            audio_files.append({
                'chart_id': chart_id,
                'audio_path': str(audio_path),
                'text': text,
                'success': success
            })
        return audio_files