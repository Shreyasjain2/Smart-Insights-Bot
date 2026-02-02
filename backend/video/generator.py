"""
Video generation using MoviePy
"""

import PIL.Image
# Monkey patch ANTIALIAS back into PIL before MoviePy looks for it
if not hasattr(PIL.Image, 'ANTIALIAS'):
    PIL.Image.ANTIALIAS = PIL.Image.Resampling.LANCZOS

from pathlib import Path
from typing import List, Dict, Any
from moviepy.editor import ImageClip, AudioFileClip, concatenate_videoclips, CompositeVideoClip
from backend.config import settings


class VideoGenerator:
    """Generates video from charts and audio"""
    
    def __init__(self):
        pass
    
    def generate_video(
        self,
        chart_audio_pairs: List[Dict[str, Any]],
        output_path: Path,
        fps: int = None,
        resolution: tuple = None
    ) -> bool:
        """
        Generate video from chart images and audio files
        
        Args:
            chart_audio_pairs: List of dicts with 'chart_path' and 'audio_path'
            output_path: Path to save video
            fps: Frames per second
            resolution: Video resolution (width, height)
            
        Returns:
            True if successful
        """
        if fps is None:
            fps = settings.video_fps
        
        if resolution is None:
            res_str = settings.video_resolution
            resolution = tuple(map(int, res_str.split('x')))
        
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        clips = []
        
        for pair in chart_audio_pairs:
            chart_path = Path(pair['chart_path'])
            audio_path = Path(pair['audio_path'])
            
            if not chart_path.exists():
                continue
            
            # Load audio
            if audio_path.exists() and audio_path.stat().st_size > 0:
                try:
                    audio = AudioFileClip(str(audio_path))
                    duration = audio.duration
                except:
                    duration = 3.0  # Default duration
            else:
                duration = 3.0  # Default duration
                audio = None
            
            # Create image clip
            try:
                image_clip = ImageClip(str(chart_path), duration=duration)
                image_clip = image_clip.resize(resolution)
                
                # Add fade in/out
                image_clip = image_clip.fadein(0.5).fadeout(0.5)
                
                # Add audio if available
                if audio:
                    image_clip = image_clip.set_audio(audio)
                
                clips.append(image_clip)
            except Exception as e:
                print(f"Error processing {chart_path}: {e}")
                continue
        
        if not clips:
            return False
        
        # Concatenate clips
        try:
            final_clip = concatenate_videoclips(clips, method="compose")
            
            # Write video
            final_clip.write_videofile(
                str(output_path),
                fps=fps,
                codec='libx264',
                audio_codec='aac'
            )
            
            # Clean up
            final_clip.close()
            for clip in clips:
                clip.close()
            
            return True
        except Exception as e:
            print(f"Video generation error: {e}")
            return False
