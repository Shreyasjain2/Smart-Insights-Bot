# Quick Start Guide

Get Smart Insights running in 5 minutes!

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Configure Environment

Create a `.env` file:

```bash
# Copy the example
cp .env.example .env
```

Then edit `.env` and add your API keys:

```bash
# Required: Groq API key for LLM
LLM_API_KEY=gsk_your_groq_api_key_here

# Optional: Google Cloud TTS API key for audio
TTS_API_KEY=your_google_cloud_api_key_here
```

**Get your API keys**:
- **Groq API key**: https://console.groq.com/ (for LLM features)
- **Google TTS API key**: https://console.cloud.google.com/ (for audio generation)

**Note**: 
- If you don't have an LLM API key, the system will use mock responses for testing.
- If you don't have a TTS API key, the system will generate silent audio files.

## Step 3: Start the Server

```bash
uvicorn backend.main:app --reload
```

The API will be available at `http://localhost:8000`

## Step 4: Test the API

### Using curl:

```bash
# 1. Upload a file
curl -X POST "http://localhost:8000/upload/" -F "file=@your_data.csv"

# Save the file_id from the response, then:

# 2. Analyze
curl -X POST "http://localhost:8000/analyze/" \
  -H "Content-Type: application/json" \
  -d '{"file_id": "YOUR_FILE_ID"}'

# 3. Generate charts
curl -X POST "http://localhost:8000/generate_charts/" \
  -H "Content-Type: application/json" \
  -d '{"file_id": "YOUR_FILE_ID"}'

# 4. Generate video
curl -X POST "http://localhost:8000/generate_video/" \
  -H "Content-Type: application/json" \
  -d '{"file_id": "YOUR_FILE_ID"}'
```

### Using Python:

```bash
python test_api.py your_data.csv
```

## Step 5: View Results

- **Charts**: `charts/` directory
- **Audio**: `tts/` directory  
- **Video**: `video/` directory
- **Schema**: `profiling/` directory

## Sample Data

Create a test CSV file `test_data.csv`:

```csv
name,age,salary,department
Alice,30,75000,Engineering
Bob,25,65000,Marketing
Charlie,35,85000,Engineering
Diana,28,70000,Sales
Eve,32,80000,Engineering
```

## Troubleshooting

### Port Already in Use
```bash
uvicorn backend.main:app --reload --port 8001
```

### Missing Dependencies
```bash
pip install --upgrade -r requirements.txt
```

### Docker Not Running (for sandbox)
The system will fall back to local execution. For production, ensure Docker is running.

## Next Steps

- Read `SETUP.md` for detailed configuration
- Read `ARCHITECTURE.md` for system design
- Check `README.md` for full documentation
