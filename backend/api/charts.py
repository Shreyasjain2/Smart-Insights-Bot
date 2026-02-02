"""
Chart generation endpoint
"""
from fastapi import APIRouter, HTTPException
from pathlib import Path
from pydantic import BaseModel
from typing import List, Dict, Any
from backend.config import settings
from backend.llm.planner import InsightPlanner
from backend.llm.code_generator import ChartCodeGenerator
from backend.sandbox.executor import SandboxExecutor
from backend.charts.metadata import ChartMetadata
from backend.profiling.schema import SchemaExtractor

router = APIRouter()


class GenerateChartsRequest(BaseModel):
    file_id: str


@router.post("/")
async def generate_charts(request: GenerateChartsRequest):
    """
    Generate charts from analyzed data
    
    Returns:
        List of generated charts and metadata
    """
    # Load schema
    profiling_dir = Path(settings.profiling_dir)
    schema_path = profiling_dir / f"{request.file_id}_schema.json"
    
    if not schema_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Schema not found. Please analyze the file first."
        )
    
    # Load schema
    import json
    with open(schema_path, 'r') as f:
        schema = json.load(f)
    
    # Find data file
    uploads_dir = Path(settings.uploads_dir)
    data_file_path = None
    for ext in ['.csv', '.xlsx', '.xls', '.sqlite', '.db']:
        candidate = uploads_dir / f"{request.file_id}{ext}"
        if candidate.exists():
            data_file_path = candidate
            break
    
    if not data_file_path:
        raise HTTPException(status_code=404, detail="Data file not found")
    
    try:
        # Plan insights
        planner = InsightPlanner()
        plan = planner.plan_insights(schema)

        insights = plan.get('insights', [])
        if not insights:
            print(f"DEBUG: InsightPlanner returned 0 insights for {request.file_id}")
            return {
                "file_id": request.file_id,
                "charts_generated": 0,
                "status": "failed_no_insights",
                "detail": "AI could not identify any valid charts for this data schema."
            }
        
        # Save plan
        llm_dir = Path(settings.profiling_dir)  # Using profiling dir for now
        plan_path = llm_dir / f"{request.file_id}_plan.json"
        planner.save_plan(plan, plan_path)
        
        # Generate charts
        code_generator = ChartCodeGenerator()
        executor = SandboxExecutor()
        charts_dir = Path(settings.charts_dir)
        charts_dir.mkdir(parents=True, exist_ok=True)
        
        chart_metadata_list = []
        
        for i, insight in enumerate(plan.get('insights', [])):
            chart_id = f"{request.file_id}_chart_{i}"
            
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
                else:
                    print(f"Chart generation failed for {chart_id}: {result.get('error')}")
            
            except Exception as e:
                print(f"Error generating chart {chart_id}: {e}")
                continue
        
        # Save metadata
        metadata_path = charts_dir / f"{request.file_id}_metadata.json"
        ChartMetadata.save_metadata(chart_metadata_list, metadata_path)
        
        return {
            "file_id": request.file_id,
            "charts_generated": len(chart_metadata_list),
            "charts": chart_metadata_list,
            "metadata_path": str(metadata_path),
            "status": "completed"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chart generation failed: {str(e)}")
