# Architecture Overview

## System Design

Smart Insights is a multi-phase data analysis pipeline that transforms raw data files into video summaries with AI-generated insights.

## Pipeline Flow

```
File Upload → Data Ingestion → Profiling → LLM Planning → 
Code Generation → Sandbox Execution → Chart Metadata → 
Explanation Generation → TTS → Video Compilation
```

## Phase Breakdown

### PHASE 0: Project Setup
- **Structure**: Modular backend with separate modules for each phase
- **Stack**: Python 3.10+, FastAPI, Docker
- **Dependencies**: pandas, numpy, matplotlib, seaborn, transformers, moviepy, TTS

### PHASE 1: File Upload & Ingestion
- **Module**: `backend/ingestion/loader.py`
- **Supports**: CSV, XLSX, SQLite, SQL dumps
- **Validation**: File size limits, row/column checks
- **Output**: Loaded pandas DataFrame

### PHASE 2: Data Profiling
- **Module**: `backend/profiling/schema.py`
- **Extracts**: Column types, null percentages, statistics, sample rows
- **Detects**: Column roles (categorical, numerical, datetime)
- **Output**: JSON schema file

### PHASE 3: Insight Planning (LLM #1)
- **Module**: `backend/llm/planner.py`
- **Input**: Schema metadata only (no raw data)
- **Process**: LLM analyzes schema and suggests insights
- **Output**: Chart plan with types, columns, aggregations
- **Validation**: Ensures chart types and columns are valid

### PHASE 4: Chart Code Generation (LLM #2)
- **Module**: `backend/llm/code_generator.py`
- **Process**: LLM generates matplotlib/seaborn code
- **Rules**: Strict validation - no file I/O, no dangerous imports
- **Output**: Python code string for each chart

### PHASE 5: Sandboxed Execution
- **Module**: `backend/sandbox/executor.py`
- **Environment**: Docker container with limited resources
- **Security**: Network disabled, memory limits, timeouts
- **Fallback**: Local execution if Docker unavailable
- **Output**: Chart PNG files

### PHASE 6: Chart Metadata
- **Module**: `backend/charts/metadata.py`
- **Stores**: Chart ID, file path, title, type, columns used
- **Output**: JSON metadata file

### PHASE 7: Natural Language Explanation (LLM #3)
- **Module**: `backend/llm/explainer.py`
- **Process**: LLM generates 1-2 sentence explanations
- **Constraints**: < 40 words, non-technical language
- **Output**: Explanation text per chart

### PHASE 8: Text-to-Speech
- **Module**: `backend/tts/generator.py`
- **Engine**: Coqui TTS (offline)
- **Fallback**: Silent audio if TTS unavailable
- **Output**: WAV audio files

### PHASE 9: Video Generation
- **Module**: `backend/video/generator.py`
- **Tool**: MoviePy
- **Process**: Combines chart images with audio, adds transitions
- **Output**: MP4 video file

### PHASE 10: Validation
- **Module**: `backend/validation/validator.py`
- **Checks**: Chart files exist, audio files valid, explanations length
- **Output**: Validation results

### PHASE 11: API Exposure
- **Endpoints**: `/upload`, `/analyze`, `/generate_charts`, `/generate_video`
- **Framework**: FastAPI
- **Returns**: JSON responses with file paths and metadata

## Security Considerations

1. **Sandbox Execution**: Code runs in isolated Docker containers
2. **Code Validation**: Forbidden imports and patterns detected
3. **Resource Limits**: CPU timeout, memory limits enforced
4. **No Data Leakage**: LLM only receives metadata, not raw data

## Scalability

- **Modular Design**: Each phase is independent
- **Async Support**: FastAPI supports async operations
- **Docker**: Easy horizontal scaling
- **Stateless**: Each request is independent

## Error Handling

- **Graceful Degradation**: Fallbacks for LLM, TTS, Docker
- **Retry Logic**: Chart generation retries up to 2 times
- **Validation**: Multiple validation checkpoints
- **Error Messages**: Clear error reporting at each stage

## Configuration

All settings in `backend/config.py`:
- File size limits
- Sandbox timeouts
- LLM model selection
- TTS model selection
- Video settings

## Future Enhancements

- Support for more file formats (Parquet, JSON)
- Additional chart types
- Custom LLM providers
- Real-time progress updates
- Batch processing
- Caching for repeated analyses
