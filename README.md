# Smart Insights - Data Analysis & Visualization Pipeline

An intelligent data analysis system that automatically generates insights, charts, explanations, and video summaries from uploaded data files.

## Features

- 📊 **Multi-format Support**: CSV, XLSX, SQLite, SQL dumps
- 🔍 **Automatic Data Profiling**: Schema extraction and column analysis
- 🧠 **AI-Powered Insights**: LLM-based chart planning and explanation generation
- 📈 **Chart Generation**: Automated visualization creation
- 🔐 **Sandboxed Execution**: Secure code execution in Docker containers
- 🔊 **Text-to-Speech**: Google Cloud TTS for natural language audio explanations
- 🎬 **Video Generation**: Combined charts and audio into video summaries

## Project Structure

```
/backend
  /ingestion      - File upload and data loading
  /profiling      - Data profiling and schema extraction
  /llm            - LLM integration for planning and explanations
  /sandbox        - Sandboxed code execution
  /charts         - Chart generation and storage
  /tts            - Text-to-speech generation
  /video          - Video compilation
```

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your Groq API key (get from https://console.groq.com/)
# See API_KEYS.md or GROQ_SETUP.md for details
```

3. Run with Docker:
```bash
docker-compose up
```

4. Or run locally:
```bash
uvicorn backend.main:app --reload
```

## API Endpoints

- `POST /upload` - Upload data file
- `POST /analyze` - Analyze uploaded data
- `POST /generate_charts` - Generate chart visualizations
- `POST /generate_video` - Create final video summary

## License

MIT
