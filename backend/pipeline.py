"""
Main pipeline orchestrator - runs the complete workflow
"""
from pathlib import Path
from typing import Dict, Any
from backend.ingestion.loader import DataLoader
from backend.profiling.schema import SchemaExtractor
from backend.llm.planner import InsightPlanner
from backend.llm.code_generator import ChartCodeGenerator
from backend.sandbox.executor import SandboxExecutor
from backend.charts.metadata import ChartMetadata
from backend.llm.explainer import ChartExplainer
from backend.tts.generator import TTSGenerator
from backend.video.generator import VideoGenerator
from backend.config import settings


class Pipeline:
    """Orchestrates the complete data analysis pipeline"""
    
    def __init__(self):
        self.loader = DataLoader()
        self.schema_extractor = SchemaExtractor()
        self.planner = InsightPlanner()
        self.code_generator = ChartCodeGenerator()
        self.executor = SandboxExecutor()
        self.explainer = ChartExplainer()
        self.tts_generator = TTSGenerator()
        self.video_generator = VideoGenerator()
    
    def run(
        self,
        file_path: Path,
        file_id: str
    ) -> Dict[str, Any]:
        """
        Run complete pipeline from file to video
        
        Args:
            file_path: Path to data file
            file_id: Unique file identifier
            
        Returns:
            Dictionary with all results
        """
        results = {
            'file_id': file_id,
            'stages': {}
        }
        
        try:
            # PHASE 1: Load data
            df = self.loader.load_file(file_path)
            results['stages']['ingestion'] = {
                'status': 'success',
                'rows': len(df),
                'columns': len(df.columns)
            }
            
            # PHASE 2: Profile data
            schema = self.schema_extractor.extract_schema(df)
            schema_path = Path(settings.profiling_dir) / f"{file_id}_schema.json"
            self.schema_extractor.save_schema(schema, schema_path)
            results['stages']['profiling'] = {
                'status': 'success',
                'schema_path': str(schema_path)
            }
            
            # PHASE 3: Plan insights
            plan = self.planner.plan_insights(schema)
            plan_path = Path(settings.profiling_dir) / f"{file_id}_plan.json"
            self.planner.save_plan(plan, plan_path)
            results['stages']['planning'] = {
                'status': 'success',
                'insights_count': len(plan.get('insights', [])),
                'plan_path': str(plan_path)
            }
            
            # PHASE 4-5: Generate charts
            charts_dir = Path(settings.charts_dir)
            charts_dir.mkdir(parents=True, exist_ok=True)
            chart_metadata_list = []
            
            for i, insight in enumerate(plan.get('insights', [])):
                chart_id = f"{file_id}_chart_{i}"
                
                try:
                    code = self.code_generator.generate_chart_code(insight, chart_id)
                    result = self.executor.execute_code(
                        code=code,
                        data_file_path=file_path,
                        chart_id=chart_id
                    )
                    
                    if result['success']:
                        chart_path = Path(result['chart_path'])
                        metadata = ChartMetadata.create_metadata(
                            chart_id=chart_id,
                            chart_path=chart_path,
                            insight=insight
                        )
                        chart_metadata_list.append(metadata)
                except Exception as e:
                    print(f"Chart {chart_id} failed: {e}")
                    continue
            
            metadata_path = charts_dir / f"{file_id}_metadata.json"
            ChartMetadata.save_metadata(chart_metadata_list, metadata_path)
            results['stages']['charts'] = {
                'status': 'success',
                'charts_generated': len(chart_metadata_list),
                'metadata_path': str(metadata_path)
            }
            
            # PHASE 6-7: Generate explanations
            explanations = self.explainer.generate_explanations(chart_metadata_list)
            explanations_path = charts_dir / f"{file_id}_explanations.json"
            self.explainer.save_explanations(explanations, explanations_path)
            results['stages']['explanations'] = {
                'status': 'success',
                'explanations_path': str(explanations_path)
            }
            
            # PHASE 8: Generate TTS
            tts_dir = Path(settings.tts_dir)
            audio_files = self.tts_generator.generate_all_audio(explanations, tts_dir)
            results['stages']['tts'] = {
                'status': 'success',
                'audio_files': len(audio_files)
            }
            
            # PHASE 9: Generate video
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
            
            video_dir = Path(settings.video_dir)
            video_path = video_dir / f"{file_id}_summary.mp4"
            video_success = self.video_generator.generate_video(
                chart_audio_pairs, video_path
            )
            
            results['stages']['video'] = {
                'status': 'success' if video_success else 'failed',
                'video_path': str(video_path) if video_success else None
            }
            
            results['status'] = 'completed'
            
        except Exception as e:
            results['status'] = 'failed'
            results['error'] = str(e)
        
        return results
