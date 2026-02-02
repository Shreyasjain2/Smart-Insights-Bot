"""
File upload endpoint
"""
from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
import aiofiles
from backend.config import settings

router = APIRouter()


@router.post("/")
async def upload_file(file: UploadFile = File(...)):
    """
    Upload a data file (CSV, XLSX, SQLite, SQL)
    
    Returns:
        File ID and metadata
    """
    # Validate file extension
    file_ext = Path(file.filename).suffix.lower()
    supported_extensions = {'.csv', '.xlsx', '.xls', '.sqlite', '.db', '.sql'}
    
    if file_ext not in supported_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Supported: {supported_extensions}"
        )
    
    # Create uploads directory
    uploads_dir = Path(settings.uploads_dir)
    uploads_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate unique filename
    import uuid
    file_id = str(uuid.uuid4())
    file_path = uploads_dir / f"{file_id}{file_ext}"
    
    # Check file size
    file_size = 0
    async with aiofiles.open(file_path, 'wb') as f:
        while chunk := await file.read(1024 * 1024):  # 1MB chunks
            file_size += len(chunk)
            if file_size > settings.max_file_size_mb * 1024 * 1024:
                file_path.unlink()  # Delete partial file
                raise HTTPException(
                    status_code=400,
                    detail=f"File too large. Max size: {settings.max_file_size_mb}MB"
                )
            await f.write(chunk)
    
    # Validate file was uploaded
    if not file_path.exists():
        raise HTTPException(status_code=500, detail="File upload failed")
    
    return {
        "file_id": file_id,
        "filename": file.filename,
        "file_path": str(file_path),
        "file_size": file_size,
        "status": "uploaded"
    }
