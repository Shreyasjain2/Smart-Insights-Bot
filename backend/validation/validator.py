"""
Pipeline validation and quality checks
"""
from pathlib import Path
from typing import List, Dict, Any


class PipelineValidator:
    """Validates pipeline outputs"""
    
    @staticmethod
    def validate_charts(chart_metadata_list: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Validate generated charts"""
        results = {
            'valid': True,
            'issues': []
        }
        
        for metadata in chart_metadata_list:
            chart_path = Path(metadata.get('file_path', ''))
            
            if not chart_path.exists():
                results['valid'] = False
                results['issues'].append(f"Chart not found: {chart_path}")
                continue
            
            if chart_path.stat().st_size == 0:
                results['valid'] = False
                results['issues'].append(f"Chart file is empty: {chart_path}")
        
        return results
    
    @staticmethod
    def validate_audio(audio_files: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Validate generated audio files"""
        results = {
            'valid': True,
            'issues': []
        }
        
        for audio in audio_files:
            audio_path = Path(audio.get('audio_path', ''))
            
            if not audio_path.exists():
                results['valid'] = False
                results['issues'].append(f"Audio not found: {audio_path}")
                continue
            
            if audio_path.stat().st_size == 0:
                results['valid'] = False
                results['issues'].append(f"Audio file is empty: {audio_path}")
        
        return results
    
    @staticmethod
    def validate_explanations(explanations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Validate explanations"""
        results = {
            'valid': True,
            'issues': []
        }
        
        for exp in explanations:
            text = exp.get('explanation', '')
            word_count = len(text.split())
            
            if word_count > 40:
                results['valid'] = False
                results['issues'].append(
                    f"Explanation too long ({word_count} words): {exp.get('chart_id')}"
                )
            
            if not text or len(text.strip()) == 0:
                results['valid'] = False
                results['issues'].append(f"Empty explanation: {exp.get('chart_id')}")
        
        return results
    
    @staticmethod
    def validate_video(video_path: Path) -> Dict[str, Any]:
        """Validate generated video"""
        results = {
            'valid': True,
            'issues': []
        }
        
        if not video_path.exists():
            results['valid'] = False
            results['issues'].append(f"Video not found: {video_path}")
            return results
        
        if video_path.stat().st_size == 0:
            results['valid'] = False
            results['issues'].append(f"Video file is empty: {video_path}")
        
        return results
