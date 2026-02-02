"""
Video generation endpoint
"""
from fastapi import APIRouter, HTTPException
from pathlib import Path
from pydantic import BaseModel
from backend.config import settings
from backend.charts.metadata import ChartMetadata
from backend.llm.explainer import ChartExplainer
from backend.tts.generator import TTSGenerator
from backend.video.generator import VideoGenerator
from backend.validation.validator import PipelineValidator

router = APIRouter()


class GenerateVideoRequest(BaseModel):
    file_id: str


@router.post("/")
async def generate_video(request: GenerateVideoRequest):
    """
    Generate video summary from charts
    
    Returns:
        Video file path and metadata
    """
    # Load chart metadata
    charts_dir = Path(settings.charts_dir)
    metadata_path = charts_dir / f"{request.file_id}_metadata.json"
    
    if not metadata_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Chart metadata not found. Please generate charts first."
        )
    
    try:
        # Load metadata
        chart_metadata_list = ChartMetadata.load_metadata(metadata_path)
        
        if not chart_metadata_list:
            raise HTTPException(
                status_code=400,
                detail="No charts available for video generation"
            )
        
        # Generate explanations
        explainer = ChartExplainer()
        explanations = explainer.generate_explanations(chart_metadata_list)
        
        # Save explanations
        explanations_path = charts_dir / f"{request.file_id}_explanations.json"
        explainer.save_explanations(explanations, explanations_path)
        
        # Generate TTS audio
        tts_generator = TTSGenerator()
        tts_dir = Path(settings.tts_dir)
        audio_files = tts_generator.generate_all_audio(explanations, tts_dir)
        
        # Prepare chart-audio pairs
        chart_audio_pairs = []
        audio_dict = {a['chart_id']: a for a in audio_files}
        
        for metadata in chart_metadata_list:
            chart_id = metadata['chart_id']
            audio_info = audio_dict.get(chart_id, {})
            
            chart_audio_pairs.append({
                'chart_path': metadata['file_path'],
                'audio_path': audio_info.get('audio_path', ''),
                'chart_id': chart_id
            })
        
        # Generate video
        video_generator = VideoGenerator()
        video_dir = Path(settings.video_dir)
        video_dir.mkdir(parents=True, exist_ok=True)
        video_path = video_dir / f"{request.file_id}_summary.mp4"
        
        success = video_generator.generate_video(chart_audio_pairs, video_path)
        
        if not success:
            raise HTTPException(
                status_code=500,
                detail="Video generation failed"
            )
        
        # Validate outputs
        validator = PipelineValidator()
        video_validation = validator.validate_video(video_path)
        chart_validation = validator.validate_charts(chart_metadata_list)
        audio_validation = validator.validate_audio(audio_files)
        explanation_validation = validator.validate_explanations(explanations)
        
        return {
            "file_id": request.file_id,
            "video_path": str(video_path),
            "charts_count": len(chart_audio_pairs),
            "explanations_path": str(explanations_path),
            "validation": {
                "video": video_validation,
                "charts": chart_validation,
                "audio": audio_validation,
                "explanations": explanation_validation
            },
            "status": "completed"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Video generation failed: {str(e)}")
