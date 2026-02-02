"""
Data analysis endpoint
"""
from fastapi import APIRouter, HTTPException
from pathlib import Path
from pydantic import BaseModel
from backend.config import settings
from backend.ingestion.loader import DataLoader
from backend.profiling.schema import SchemaExtractor

router = APIRouter()


class AnalyzeRequest(BaseModel):
    file_id: str


@router.post("/run")
async def analyze_data(request: AnalyzeRequest):
    """
    Analyze uploaded data file and generate schema
    
    Returns:
        Schema and profiling information
    """
    # Find uploaded file
    uploads_dir = Path(settings.uploads_dir)
    file_path = None
    
    for ext in ['.csv', '.xlsx', '.xls', '.sqlite', '.db', '.sql']:
        candidate = uploads_dir / f"{request.file_id}{ext}"
        if candidate.exists():
            file_path = candidate
            break
    
    if not file_path:
        raise HTTPException(status_code=404, detail="File not found")
    
    try:
        # Load data
        df = DataLoader.load_file(file_path)
        
        # Extract schema
        schema = SchemaExtractor.extract_schema(df)
        
        # Save schema
        profiling_dir = Path(settings.profiling_dir)
        profiling_dir.mkdir(parents=True, exist_ok=True)
        schema_path = profiling_dir / f"{request.file_id}_schema.json"
        SchemaExtractor.save_schema(schema, schema_path)
        
        return {
            "file_id": request.file_id,
            "schema": schema,
            "schema_path": str(schema_path),
            "status": "analyzed"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")
