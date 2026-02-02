from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from backend.config import settings

app = FastAPI(
    title="Smart Insights API",
    version="1.0.0",
    docs_url="/dev/docs",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Modular Routing ---
from backend.api import upload, analyze, charts, video
        
app.include_router(upload.router, prefix="/upload", tags=["Upload"])
app.include_router(analyze.router, prefix="/analyze", tags=["Analyze"])
app.include_router(charts.router, prefix="/generate_charts", tags=["Charts"])
app.include_router(video.router, prefix="/generate_video", tags=["Video"])

@app.get("/", response_class=HTMLResponse)
async def root():
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Smart Insights | Live Dashboard</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
        <style>
            .glass { background: rgba(30, 41, 59, 0.7); backdrop-filter: blur(12px); }
            .custom-scrollbar::-webkit-scrollbar { width: 6px; }
            .custom-scrollbar::-webkit-scrollbar-thumb { background: #334155; border-radius: 10px; }
        </style>
    </head>
    <body class="bg-slate-950 text-slate-100 font-sans min-h-screen">
        <div class="max-w-7xl mx-auto p-8">
            <header class="flex justify-between items-center mb-12">
                <div>
                    <h1 class="text-4xl font-black tracking-tight text-transparent bg-clip-text bg-gradient-to-r from-cyan-400 to-blue-600">
                        SMART INSIGHTS
                    </h1>
                    <p class="text-slate-500 font-medium">Data-to-Video Intelligence Pipeline</p>
                </div>
                <div class="flex items-center gap-4">
                    <span id="status-dot" class="flex h-3 w-3 rounded-full bg-emerald-500"></span>
                    <a href="/dev/docs" class="text-xs font-bold uppercase tracking-widest text-slate-400 hover:text-white transition">API Docs</a>
                </div>
            </header>

            <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
                <div class="lg:col-span-2 space-y-6">
                    <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                        
                        <div class="glass p-6 rounded-3xl border border-slate-800 shadow-2xl">
                            <h3 class="flex items-center gap-2 font-bold mb-4 text-blue-400">
                                <i class="fas fa-file-upload"></i> 1. Ingest Data
                            </h3>
                            <input type="file" id="fileInput" class="block w-full text-sm text-slate-400
                                file:mr-4 file:py-2 file:px-4
                                file:rounded-full file:border-0
                                file:text-sm file:font-semibold
                                file:bg-blue-500/10 file:text-blue-400
                                hover:file:bg-blue-500/20 mb-4 cursor-pointer">
                            <button onclick="handleUpload()" class="w-full bg-blue-600 hover:bg-blue-500 py-2 rounded-xl font-bold transition">Run Upload</button>
                        </div>

                        <div class="glass p-6 rounded-3xl border border-slate-800 shadow-2xl">
                            <h3 class="flex items-center gap-2 font-bold mb-4 text-purple-400">
                                <i class="fas fa-microchip"></i> 2. AI Analysis
                            </h3>
                            <button onclick="handleAnalyze()" class="w-full bg-purple-600/20 hover:bg-purple-600/40 border border-purple-500/50 py-2 rounded-xl font-bold transition text-purple-400">
                                Trigger Insights
                            </button>
                        </div>

                        <div class="glass p-6 rounded-3xl border border-slate-800 shadow-2xl">
                            <h3 class="flex items-center gap-2 font-bold mb-4 text-emerald-400">
                                <i class="fas fa-chart-pie"></i> 3. Visuals
                            </h3>
                            <button onclick="handleCharts()" class="w-full bg-emerald-600/20 hover:bg-emerald-600/40 border border-emerald-500/50 py-2 rounded-xl font-bold transition text-emerald-400">
                                Generate Plots
                            </button>
                        </div>

                        <div class="glass p-6 rounded-3xl border border-slate-800 shadow-2xl">
                            <h3 class="flex items-center gap-2 font-bold mb-4 text-red-400">
                                <i class="fas fa-film"></i> 4. Video Reel
                            </h3>
                            <button onclick="handleVideo()" class="w-full bg-red-600/20 hover:bg-red-600/40 border border-red-500/50 py-2 rounded-xl font-bold transition text-red-400">
                                Create Video
                            </button>
                        </div>
                    </div>
                </div>

                <div class="lg:col-span-1">
                    <div class="glass border border-slate-800 rounded-3xl h-full flex flex-col overflow-hidden shadow-2xl">
                        <div class="bg-slate-800/50 px-6 py-4 border-b border-slate-700 flex justify-between items-center">
                            <span class="text-xs font-black uppercase tracking-widest text-slate-400">System Output</span>
                            <button onclick="clearConsole()" class="text-xs text-slate-500 hover:text-white">Clear</button>
                        </div>
                        <div id="console" class="p-6 font-mono text-xs space-y-2 overflow-y-auto max-h-[500px] flex-grow custom-scrollbar">
                            <div class="text-emerald-400">> System Ready. Awaiting data...</div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <script>
            const consoleEl = document.getElementById('console');
            window.currentFileId = null;

            function logToConsole(message, type = 'info') {
                const div = document.createElement('div');
                const colors = {
                    info: 'text-slate-400',
                    success: 'text-emerald-400',
                    error: 'text-red-400',
                    cmd: 'text-blue-400'
                };
                div.className = colors[type] || colors.info;
                div.innerHTML = `<span class="opacity-50">[${new Date().toLocaleTimeString()}]</span> > ${message}`;
                consoleEl.appendChild(div);
                consoleEl.scrollTop = consoleEl.scrollHeight;
            }

            function clearConsole() { 
                consoleEl.innerHTML = ''; 
                logToConsole('Console cleared.'); 
            }

            async function handleUpload() {
                const fileInput = document.getElementById('fileInput');
                if (!fileInput.files[0]) {
                    logToConsole('Please select a file first!', 'error');
                    return;
                }

                const formData = new FormData();
                formData.append('file', fileInput.files[0]);
                logToConsole(`Uploading ${fileInput.files[0].name}...`, 'cmd');

                try {
                    const response = await fetch('/upload/', {
                        method: 'POST',
                        body: formData
                    });
                    const data = await response.json();
                    window.currentFileId = data.file_id || data.id; 
                    logToConsole('Upload Successful! File ID: ' + window.currentFileId, 'success');
                } catch (err) {
                    logToConsole('Upload Failed: ' + err.message, 'error');
                }
            }

            async function handleAnalyze() {
                if (!window.currentFileId) {
                    logToConsole('Error: No File ID found. Upload a file first.', 'error');
                    return;
                }
                logToConsole(`Triggering AI Analysis for: ${window.currentFileId}...`, 'cmd');
                try {
                    const response = await fetch('/analyze/run', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ file_id: window.currentFileId })
                    });
                    const data = await response.json();
                    if (response.ok) {
                        logToConsole('Analysis Complete: ' + (data.status || 'Success'), 'success');
                    } else {
                        logToConsole('Analysis Error: ' + (data.detail || 'Unknown error'), 'error');
                    }
                } catch (err) {
                    logToConsole('Fetch Error: ' + err.message, 'error');
                }
            }

            async function handleCharts() {
                if (!window.currentFileId) {
                    logToConsole('Error: No File ID found. Analyze first.', 'error');
                    return;
                }
                logToConsole(`Generating charts for: ${window.currentFileId}...`, 'cmd');
                try {
                    const response = await fetch('/generate_charts/', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ file_id: window.currentFileId })
                    });
                    const data = await response.json();
                    if (response.ok) {
                        logToConsole(`Success! Generated ${data.charts_generated} charts.`, 'success');
                    } else {
                        logToConsole('Chart Error: ' + (data.detail || 'Generation failed'), 'error');
                    }
                } catch (err) {
                    logToConsole('Fetch Error: ' + err.message, 'error');
                }
            }

            async function handleVideo() {
                if (!window.currentFileId) {
                    logToConsole('Error: No File ID found.', 'error');
                    return;
                }
                logToConsole(`Assembling Video Reel for: ${window.currentFileId}...`, 'cmd');
                try {
                    const response = await fetch('/generate_video/', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ file_id: window.currentFileId })
                    });
                    const data = await response.json();
                    if (response.ok) {
                        logToConsole('Video Generated Successfully!', 'success');
                        logToConsole('Saved to: ' + (data.video_path || 'output folder'), 'info');
                    } else {
                        logToConsole('Video Error: ' + (data.detail || 'Failed'), 'error');
                    }
                } catch (err) {
                    logToConsole('Fetch Error: ' + err.message, 'error');
                }
            }
        </script>
    </body>
    </html>
    """

@app.get("/health")
async def health():
    return {"status": "healthy"}