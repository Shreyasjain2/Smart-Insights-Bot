"""
LangGraph Pipeline Automation
Orchestrates the complete data-to-video pipeline without manual intervention
"""
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END
from pathlib import Path
import asyncio
import uuid

# Import existing modules (no changes to them)
from backend.config import settings
from backend.ingestion.loader import DataLoader
from backend.profiling.schema import SchemaExtractor
from backend.llm.planner import InsightPlanner
from backend.llm.code_generator import ChartCodeGenerator
from backend.llm.explainer import ChartExplainer
from backend.sandbox.executor import SandboxExecutor
from backend.charts.metadata import ChartMetadata
from backend.tts.generator import TTSGenerator
from backend.video.generator import VideoGenerator
from backend.validation.validator import PipelineValidator


# State definition
class PipelineState(TypedDict):
    """State that flows through the pipeline"""
    file_path: str
    file_id: str
    schema: dict
    schema_path: str
    plan: dict
    chart_metadata_list: list
    explanations: list
    audio_files: list
    video_path: str
    error: str
    status: str


class DataToPipelineAutomation:
    """
    LangGraph-based automation for the complete data-to-video pipeline
    """
    
    def __init__(self):
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow"""
        workflow = StateGraph(PipelineState)
        
        # Add nodes (each step in the pipeline)
        workflow.add_node("upload", self.upload_node)
        workflow.add_node("analyze", self.analyze_node)
        workflow.add_node("generate_charts", self.generate_charts_node)
        workflow.add_node("generate_video", self.generate_video_node)
        
        # Define the flow
        workflow.set_entry_point("upload")
        workflow.add_edge("upload", "analyze")
        workflow.add_edge("analyze", "generate_charts")
        workflow.add_edge("generate_charts", "generate_video")
        workflow.add_edge("generate_video", END)
        
        return workflow.compile()
    
    # ============ Node Implementations (using existing modules) ============
    
    def upload_node(self, state: PipelineState) -> PipelineState:
        """
        Step 1: Upload and validate file
        Mimics: upload.py logic
        """
        print("📤 [STEP 1/4] Uploading file...")
        
        try:
            file_path = Path(state["file_path"])
            
            # Validate file extension
            file_ext = file_path.suffix.lower()
            supported_extensions = {'.csv', '.xlsx', '.xls', '.sqlite', '.db', '.sql'}
            
            if file_ext not in supported_extensions:
                state["error"] = f"Unsupported file type: {file_ext}"
                state["status"] = "failed"
                return state
            
            # Check file exists
            if not file_path.exists():
                state["error"] = "File not found"
                state["status"] = "failed"
                return state
            
            # Generate file_id
            file_id = str(uuid.uuid4())
            
            # Copy to uploads directory
            uploads_dir = Path(settings.uploads_dir)
            uploads_dir.mkdir(parents=True, exist_ok=True)
            
            destination = uploads_dir / f"{file_id}{file_ext}"
            
            # Copy file
            import shutil
            shutil.copy2(file_path, destination)
            
            state["file_id"] = file_id
            state["file_path"] = str(destination)
            state["status"] = "uploaded"
            
            print(f"✅ Upload successful! File ID: {file_id}")
            
        except Exception as e:
            state["error"] = f"Upload failed: {str(e)}"
            state["status"] = "failed"
            print(f"❌ Upload failed: {e}")
        
        return state
    
    def analyze_node(self, state: PipelineState) -> PipelineState:
        """
        Step 2: Analyze data and extract schema
        Mimics: analyze.py logic
        """
        print("🔍 [STEP 2/4] Analyzing data...")
        
        try:
            file_path = Path(state["file_path"])
            file_id = state["file_id"]
            
            # Load data using existing module
            df = DataLoader.load_file(file_path)
            
            # Extract schema using existing module
            schema = SchemaExtractor.extract_schema(df)
            
            # Save schema
            profiling_dir = Path(settings.profiling_dir)
            profiling_dir.mkdir(parents=True, exist_ok=True)
            schema_path = profiling_dir / f"{file_id}_schema.json"
            SchemaExtractor.save_schema(schema, schema_path)
            
            state["schema"] = schema
            state["schema_path"] = str(schema_path)
            state["status"] = "analyzed"
            
            print(f"✅ Analysis complete! {schema['num_rows']} rows, {schema['num_columns']} columns")
            
        except Exception as e:
            state["error"] = f"Analysis failed: {str(e)}"
            state["status"] = "failed"
            print(f"❌ Analysis failed: {e}")
        
        return state
    
    def generate_charts_node(self, state: PipelineState) -> PipelineState:
        """
        Step 3: Generate insights and create charts
        Mimics: charts.py logic
        """
        print("📊 [STEP 3/4] Generating charts...")
        
        try:
            file_id = state["file_id"]
            schema = state["schema"]
            data_file_path = Path(state["file_path"])
            
            # Plan insights using existing module
            planner = InsightPlanner()
            plan = planner.plan_insights(schema)
            
            insights = plan.get('insights', [])
            if not insights:
                state["error"] = "No insights identified"
                state["status"] = "failed"
                print("❌ AI could not identify any valid charts")
                return state
            
            # Save plan
            llm_dir = Path(settings.profiling_dir)
            plan_path = llm_dir / f"{file_id}_plan.json"
            planner.save_plan(plan, plan_path)
            
            # Generate charts using existing modules
            code_generator = ChartCodeGenerator()
            executor = SandboxExecutor()
            charts_dir = Path(settings.charts_dir)
            charts_dir.mkdir(parents=True, exist_ok=True)
            
            chart_metadata_list = []
            
            for i, insight in enumerate(insights):
                chart_id = f"{file_id}_chart_{i}"
                
                try:
                    # Generate code
                    code = code_generator.generate_chart_code(insight, chart_id)
                    
                    # Execute in sandbox
                    result = executor.execute_code(
                        code=code,
                        data_file_path=data_file_path,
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
                    print(f"⚠️  Chart {chart_id} failed: {e}")
                    continue
            
            # Save metadata
            metadata_path = charts_dir / f"{file_id}_metadata.json"
            ChartMetadata.save_metadata(chart_metadata_list, metadata_path)
            
            state["plan"] = plan
            state["chart_metadata_list"] = chart_metadata_list
            state["status"] = "charts_generated"
            
            print(f"✅ Generated {len(chart_metadata_list)} charts successfully!")
            
        except Exception as e:
            state["error"] = f"Chart generation failed: {str(e)}"
            state["status"] = "failed"
            print(f"❌ Chart generation failed: {e}")
        
        return state
    
    def generate_video_node(self, state: PipelineState) -> PipelineState:
        """
        Step 4: Generate explanations, TTS, and final video
        Mimics: video.py logic
        """
        print("🎬 [STEP 4/4] Creating video...")
        
        try:
            file_id = state["file_id"]
            chart_metadata_list = state["chart_metadata_list"]
            
            if not chart_metadata_list:
                state["error"] = "No charts available for video"
                state["status"] = "failed"
                print("❌ No charts to create video")
                return state
            
            # Generate explanations using existing module
            explainer = ChartExplainer()
            explanations = explainer.generate_explanations(chart_metadata_list)
            
            # Save explanations
            charts_dir = Path(settings.charts_dir)
            explanations_path = charts_dir / f"{file_id}_explanations.json"
            explainer.save_explanations(explanations, explanations_path)
            
            # Generate TTS audio using existing module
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
            
            # Generate video using existing module
            video_generator = VideoGenerator()
            video_dir = Path(settings.video_dir)
            video_dir.mkdir(parents=True, exist_ok=True)
            video_path = video_dir / f"{file_id}_summary.mp4"
            
            success = video_generator.generate_video(chart_audio_pairs, video_path)
            
            if not success:
                state["error"] = "Video generation failed"
                state["status"] = "failed"
                print("❌ Video generation failed")
                return state
            
            # Validate outputs using existing module
            validator = PipelineValidator()
            video_validation = validator.validate_video(video_path)
            chart_validation = validator.validate_charts(chart_metadata_list)
            audio_validation = validator.validate_audio(audio_files)
            explanation_validation = validator.validate_explanations(explanations)
            
            state["explanations"] = explanations
            state["audio_files"] = audio_files
            state["video_path"] = str(video_path)
            state["status"] = "completed"
            
            print(f"✅ Video created successfully: {video_path}")
            print("\n" + "="*60)
            print("🎉 PIPELINE COMPLETED SUCCESSFULLY!")
            print("="*60)
            print(f"📊 Charts: {len(chart_metadata_list)}")
            print(f"🎬 Video: {video_path}")
            print(f"✓ Video validation: {video_validation}")
            print(f"✓ Charts validation: {chart_validation}")
            print(f"✓ Audio validation: {audio_validation}")
            print(f"✓ Explanations validation: {explanation_validation}")
            
        except Exception as e:
            state["error"] = f"Video generation failed: {str(e)}"
            state["status"] = "failed"
            print(f"❌ Video generation failed: {e}")
        
        return state
    
    # ============ Public API ============
    
    def run_pipeline(self, file_path: str) -> dict:
        """
        Run the complete pipeline on a data file
        
        Args:
            file_path: Path to the data file (CSV, Excel, SQLite, SQL)
            
        Returns:
            Final state dictionary with all outputs
        """
        print("\n" + "="*60)
        print("🚀 STARTING AUTOMATED DATA-TO-VIDEO PIPELINE")
        print("="*60 + "\n")
        
        # Initialize state
        initial_state = PipelineState(
            file_path=file_path,
            file_id="",
            schema={},
            schema_path="",
            plan={},
            chart_metadata_list=[],
            explanations=[],
            audio_files=[],
            video_path="",
            error="",
            status="initialized"
        )
        
        # Run the graph
        final_state = self.graph.invoke(initial_state)
        
        if final_state.get("status") == "failed":
            print("\n" + "="*60)
            print("❌ PIPELINE FAILED")
            print("="*60)
            print(f"Error: {final_state.get('error', 'Unknown error')}")
        
        return final_state


# ============ Usage Example ============

def run_automated_pipeline(data_file_path: str):
    """
    Convenience function to run the entire pipeline
    
    Usage:
        from langgraph_pipeline import run_automated_pipeline
        
        result = run_automated_pipeline("/path/to/your/data.csv")
        print(f"Video created at: {result['video_path']}")
    """
    automation = DataToPipelineAutomation()
    result = automation.run_pipeline(data_file_path)
    return result


if __name__ == "__main__":
    # Example usage
    import sys
    
    if len(sys.argv) > 1:
        data_file = sys.argv[1]
        result = run_automated_pipeline(data_file)
        
        if result["status"] == "completed":
            print(f"\n✅ Success! Video: {result['video_path']}")
        else:
            print(f"\n❌ Failed: {result.get('error', 'Unknown error')}")
    else:
        print("Usage: python langgraph_pipeline.py <path_to_data_file>")
        print("Example: python langgraph_pipeline.py /path/to/data.csv")