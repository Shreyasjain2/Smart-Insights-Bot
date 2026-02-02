# 🎬 Smart Insights - AI-Powered Data-to-Video Pipeline

<div align="center">

![Smart Insights](https://img.shields.io/badge/Smart-Insights-blue?style=for-the-badge&logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![LangGraph](https://img.shields.io/badge/LangGraph-Automated-green?style=for-the-badge)
![Python](https://img.shields.io/badge/python-3.9+-blue.svg?style=for-the-badge&logo=python&logoColor=white)

**Transform your data into insightful video presentations automatically**

[Features](#-features) • [Architecture](#-architecture) • [Quick Start](#-quick-start) • [Usage](#-usage) • [API Documentation](#-api-documentation)

</div>

---

## 📖 Overview

**Smart Insights** is an end-to-end AI-powered pipeline that transforms raw data files (CSV, Excel, SQLite) into comprehensive video presentations with narrated insights. Upload your data and get a professionally narrated video with multiple visualization charts, all automated through AI.

### 🎯 What It Does

1. **📤 Data Ingestion** - Accepts CSV, Excel, and SQLite files
2. **🔍 AI Analysis** - Automatically profiles and understands your data
3. **📊 Smart Visualizations** - Generates 6-8 relevant charts using LLM-based insight planning
4. **🗣️ Natural Explanations** - Creates clear, concise explanations for each chart
5. **🎙️ Text-to-Speech** - Converts explanations to natural-sounding audio
6. **🎬 Video Assembly** - Combines charts and narration into a polished video

---

## ✨ Features

### 🤖 **AI-Powered Intelligence**
- **LLM-Based Planning**: Uses Claude/GPT to identify meaningful insights
- **Smart Chart Selection**: Automatically chooses appropriate visualization types
- **Natural Language Generation**: Creates human-like explanations

### 🚀 **Fully Automated Pipeline**
- **LangGraph Orchestration**: Sequential workflow automation
- **Zero Manual Intervention**: Upload → Video in one click
- **Error Recovery**: Graceful handling of failures at each step

### 🎨 **Professional Output**
- **Multiple Chart Types**: Bar, line, scatter, histogram, heatmap, and more
- **High-Quality Visuals**: 150 DPI charts with clean styling
- **TTS Narration**: Natural-sounding voice explanations
- **HD Video**: Professional video output with synchronized audio

### 🏗️ **Modular Architecture**
- **Clean Separation**: Each component is independently testable
- **Extensible**: Easy to add new chart types or data sources
- **Sandboxed Execution**: Safe code generation and execution
- **Validation Suite**: Comprehensive output verification

---

## 🏛️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Smart Insights Pipeline                  │
└─────────────────────────────────────────────────────────────┘

┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   Upload     │────▶│   Analyze    │────▶│   Charts     │
│   (FastAPI)  │     │   (Schema)   │     │   (LLM+Viz)  │
└──────────────┘     └──────────────┘     └──────────────┘
                                                    │
                                                    ▼
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   Output     │◀────│   Assemble   │◀────│   Narrate    │
│   (Video)    │     │   (Video)    │     │   (TTS)      │
└──────────────┘     └──────────────┘     └──────────────┘
```

### 📁 Project Structure

```
smart-insights/
├── backend/
│   ├── api/                    # FastAPI endpoints
│   │   ├── upload.py          # File upload handler
│   │   ├── analyze.py         # Data analysis endpoint
│   │   ├── charts.py          # Chart generation endpoint
│   │   └── video.py           # Video generation endpoint
│   │
│   ├── ingestion/             # Data loading
│   │   └── loader.py          # Multi-format data loader
│   │
│   ├── profiling/             # Data profiling
│   │   └── schema.py          # Schema extraction
│   │
│   ├── llm/                   # AI/LLM components
│   │   ├── client.py          # LLM client wrapper
│   │   ├── planner.py         # Insight planning
│   │   ├── code_generator.py  # Chart code generation
│   │   └── explainer.py       # Natural language explanations
│   │
│   ├── sandbox/               # Secure code execution
│   │   └── executor.py        # Sandboxed Python runner
│   │
│   ├── charts/                # Visualization
│   │   └── metadata.py        # Chart metadata management
│   │
│   ├── tts/                   # Text-to-Speech
│   │   └── generator.py       # Audio generation
│   │
│   ├── video/                 # Video assembly
│   │   └── generator.py       # Video compilation
│   │
│   ├── validation/            # Output validation
│   │   └── validator.py       # Quality checks
│   │
│   └── config.py              # Configuration settings
│
├── langgraph_pipeline.py      # 🆕 Automated workflow
├── run_pipeline.py            # 🆕 CLI tool
├── auto_pipeline_api.py       # 🆕 FastAPI automation endpoint
├── main.py                    # FastAPI application
├── requirements.txt           # Python dependencies
└── docker-compose.yml         # Container orchestration
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- FFmpeg (for video generation)
- LLM API key (Claude/OpenAI)

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/smart-insights.git
cd smart-insights

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys
```

### Environment Variables

Create a `.env` file:

```env
# ============================================
# LLM Configuration (Groq API)
# ============================================
# Get your API key from: https://console.groq.com/
LLM_API_KEY=your_groq_api_key_here
LLM_MODEL=llama-3.1-8b-instant
LLM_BASE_URL=https://api.groq.com/
LLM_PROVIDER=groq

# ============================================
# Rate Limiting Configuration
# ============================================
# Maximum requests per minute
LLM_RATE_LIMIT_PER_MINUTE=10

# Total tokens to generate before cooldown
LLM_TOKEN_LIMIT_BEFORE_COOLDOWN=33600

# Seconds to wait after token limit is reached
LLM_COOLDOWN_SECONDS=60

# ============================================
# File Upload Limits
# ============================================
MAX_FILE_SIZE_MB=100
MAX_ROWS=1000000

# ============================================
# Sandbox Configuration
# ============================================
SANDBOX_TIMEOUT_SECONDS=30
SANDBOX_MEMORY_LIMIT_MB=512

# ============================================
# Text-to-Speech (TTS) Configuration
# ============================================
# Local or self-hosted TTS service
TTS_BASE_URL=http://localhost:4123
TTS_VOICE_NAME=alloy
TTS_EXAGGERATION=0.7
TTS_CFG_WEIGHT=0.4
TTS_TEMPERATURE=0.9

# ============================================
# Video Configuration
# ============================================
VIDEO_FPS=24
VIDEO_RESOLUTION=1920x1080

# ============================================
# Directory Paths
# ============================================
UPLOADS_DIR=uploads
CHARTS_DIR=charts
TTS_DIR=tts
VIDEO_DIR=video
PROFILING_DIR=profiling
SANDBOX_CODE_DIR=sandbox_code

# Directories
UPLOADS_DIR=./uploads
CHARTS_DIR=./charts
VIDEO_DIR=./video
TTS_DIR=./tts
PROFILING_DIR=./profiling

# Limits
MAX_FILE_SIZE_MB=100
```

---

## 💻 Usage

### Option 1: Web Interface (Recommended)

```bash
# Start the server
uvicorn main:app --reload

# Open browser
# Navigate to: http://localhost:8000
```

**Manual Mode**: Click through each step (Upload → Analyze → Charts → Video)

**Auto Mode**: Use the automated endpoint for one-click processing

### Option 2: CLI (Fastest)

```bash
# Run complete pipeline on a data file
python run_pipeline.py data/students_gpa10.csv

# Output
📤 [STEP 1/4] Uploading file...
✅ Upload successful! File ID: abc-123-def

🔍 [STEP 2/4] Analyzing data...
✅ Analysis complete! 150 rows, 8 columns

📊 [STEP 3/4] Generating charts...
✅ Generated 6 charts successfully!

🎬 [STEP 4/4] Creating video...
✅ Video created: ./video/abc-123-def_summary.mp4

🎉 PIPELINE COMPLETED SUCCESSFULLY!
```

### Option 3: Python API

```python
from langgraph_pipeline import run_automated_pipeline

# Run the complete pipeline
result = run_automated_pipeline("data/sales_data.csv")

if result["status"] == "completed":
    print(f"Video: {result['video_path']}")
    print(f"Charts: {len(result['chart_metadata_list'])}")
    print(f"File ID: {result['file_id']}")
```

### Option 4: REST API

```bash
# Upload file and run complete pipeline
curl -X POST "http://localhost:8000/auto/auto-pipeline" \
  -F "file=@data.csv"

# Response
{
  "success": true,
  "file_id": "abc-123-def",
  "video_path": "./video/abc-123-def_summary.mp4",
  "charts_count": 6,
  "status": "completed"
}
```

---

## 📚 API Documentation

### FastAPI Interactive Docs

Access the full API documentation at:
- **Swagger UI**: `http://localhost:8000/dev/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### Key Endpoints

#### 1. Upload Data
```http
POST /upload/
Content-Type: multipart/form-data

file: <CSV/Excel/SQLite file>
```

#### 2. Analyze Data
```http
POST /analyze/run
Content-Type: application/json

{
  "file_id": "abc-123-def"
}
```

#### 3. Generate Charts
```http
POST /generate_charts/
Content-Type: application/json

{
  "file_id": "abc-123-def"
}
```

#### 4. Generate Video
```http
POST /generate_video/
Content-Type: application/json

{
  "file_id": "abc-123-def"
}
```

#### 5. 🆕 Automated Pipeline
```http
POST /auto/auto-pipeline
Content-Type: multipart/form-data

file: <CSV/Excel/SQLite file>
```

---

## 🎨 Supported Visualizations

The AI automatically selects from these chart types based on your data:

| Chart Type | Use Case | Example |
|------------|----------|---------|
| **Bar** | Categorical comparisons | Sales by region |
| **Line** | Trends over time | Revenue growth |
| **Scatter** | Correlations | Price vs. demand |
| **Histogram** | Distributions | Age distribution |
| **Box** | Statistical spread | Salary ranges |
| **Heatmap** | Matrix correlations | Feature relationships |
| **Pie** | Proportions | Market share |
| **Violin** | Distribution comparison | Performance by group |

---

## 🔧 Configuration

### Chart Generation Settings

```python
# In backend/llm/planner.py
SUPPORTED_CHART_TYPES = [
    'bar', 'line', 'scatter', 'histogram', 
    'box', 'violin', 'heatmap', 'pie', 'area'
]
```

### TTS Configuration

```python
# In backend/tts/generator.py
# Configure voice, speed, and language
VOICE_SETTINGS = {
    'voice': 'en-US-Neural2-F',
    'speed': 1.0,
    'pitch': 0
}
```

### Video Settings

```python
# In backend/video/generator.py
VIDEO_CONFIG = {
    'fps': 30,
    'resolution': (1920, 1080),
    'codec': 'libx264',
    'bitrate': '5000k'
}
```

---

## 🧪 Testing

```bash
# Run all tests
pytest tests/

# Run specific test suite
pytest tests/test_ingestion.py
pytest tests/test_charts.py
pytest tests/test_video.py

# Run with coverage
pytest --cov=backend tests/
```

### Example Test Data

Sample datasets are provided in `data/`:
- `students_gpa10.csv` - Student performance data
- `sales_data.xlsx` - Sales analytics
- `analytics.sqlite` - User behavior data

---

## 🐳 Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Docker Configuration

```yaml
# docker-compose.yml
services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
    volumes:
      - ./data:/app/data
      - ./output:/app/output
```

---

## 🔒 Security

### Sandboxed Execution
- Chart generation code runs in isolated environment
- No file system access except designated output directory
- Forbidden imports and patterns blocked

### Input Validation
- File size limits enforced
- Extension whitelist validation
- Schema validation on all inputs

### API Security
- CORS configuration
- Rate limiting on endpoints
- Input sanitization

---

## 🎯 Roadmap

### Current Version (v1.0)
- ✅ Multi-format data ingestion
- ✅ AI-powered insight generation
- ✅ Automated chart creation
- ✅ TTS narration
- ✅ Video assembly
- ✅ LangGraph automation

### Planned Features (v2.0)
- [ ] Real-time streaming pipeline
- [ ] Interactive dashboard embeddings
- [ ] Multi-language TTS support
- [ ] Custom branding/themes
- [ ] Collaborative editing
- [ ] Cloud storage integration
- [ ] Scheduled pipeline runs
- [ ] Webhook notifications

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines

- Follow PEP 8 style guide
- Add unit tests for new features
- Update documentation
- Keep modularity intact

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **FastAPI** - Modern web framework
- **LangGraph** - Workflow orchestration
- **Claude/OpenAI** - LLM capabilities
- **Matplotlib/Seaborn** - Data visualization
- **FFmpeg** - Video processing

---

## 📧 Contact

- **Issues**: [GitHub Issues](https://github.com/yourusername/smart-insights/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/smart-insights/discussions)
- **Email**: your.email@example.com

---

## 📊 Example Output

### Input
```csv
Name,Math,Science,English,GPA
Alice,95,88,92,3.8
Bob,78,85,80,3.2
Charlie,92,90,88,3.7
...
```

### Generated Video Timeline
```
[0:00-0:05] Chart 1: Average GPA by Subject
[0:05-0:10] Chart 2: Student Performance Distribution
[0:10-0:15] Chart 3: Top Performers Comparison
[0:15-0:20] Chart 4: Subject Correlation Heatmap
[0:20-0:25] Chart 5: Grade Distribution Histogram
[0:25-0:30] Chart 6: Performance Trends
```

---

<div align="center">

⭐ Star this repo if you find it useful!

</div>
