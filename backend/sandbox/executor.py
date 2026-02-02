"""
Sandboxed code execution using Docker
"""
import subprocess
import json
import time
from pathlib import Path
from typing import Dict, Any, Optional
import docker
from backend.config import settings


class SandboxExecutor:
    """Executes Python code in a sandboxed Docker container"""
    
    def __init__(self):
        try:
            self.docker_client = docker.from_env()
        except:
            self.docker_client = None
    
    def execute_code(
        self,
        code: str,
        data_file_path: Path,
        chart_id: str,
        max_retries: int = 2
    ) -> Dict[str, Any]:
        """
        Execute chart generation code in sandbox
        
        Args:
            code: Python code to execute
            data_file_path: Path to data file
            chart_id: Chart identifier
            max_retries: Maximum retry attempts
            
        Returns:
            Dictionary with execution results
        """
        for attempt in range(max_retries + 1):
            try:
                result = self._execute_in_container(
                    code, data_file_path, chart_id
                )
                if result['success']:
                    return result
                
                # If failed and we have retries, try to fix code
                if attempt < max_retries:
                    code = self._attempt_fix_code(code, result.get('error', ''))
                
            except Exception as e:
                if attempt >= max_retries:
                    return {
                        'success': False,
                        'error': str(e),
                        'stdout': '',
                        'stderr': ''
                    }
        
        return result
    
    def _execute_in_container(
        self,
        code: str,
        data_file_path: Path,
        chart_id: str
    ) -> Dict[str, Any]:
        """Execute code in Docker container"""
        if not self.docker_client:
            # Fallback to local execution (less secure)
            return self._execute_locally(code, data_file_path, chart_id)
        
        # Prepare code file
        code_dir = Path(settings.sandbox_code_dir)
        code_dir.mkdir(parents=True, exist_ok=True)
        code_file = code_dir / f"{chart_id}.py"
        code_file.write_text(code)
        
        # Prepare data file path (will be mounted)
        data_path_in_container = f"/app/data/{data_file_path.name}"
        
        # Create container
        container = self.docker_client.containers.create(
            image='smart-insights-sandbox:latest',
            command=f"python /app/sandbox_code/{chart_id}.py",
            volumes={
                str(Path(settings.charts_dir).absolute()): {
                    'bind': '/app/charts',
                    'mode': 'rw'
                },
                str(code_dir.absolute()): {
                    'bind': '/app/sandbox_code',
                    'mode': 'ro'
                },
                str(data_file_path.parent.absolute()): {
                    'bind': '/app/data',
                    'mode': 'ro'
                }
            },
            mem_limit=f"{settings.sandbox_memory_limit_mb}m",
            network_disabled=True,
            remove=True
        )
        
        try:
            # Start container
            container.start()
            
            # Wait for completion with timeout
            try:
                result = container.wait(timeout=settings.sandbox_timeout_seconds)
                exit_code = result['StatusCode']
            except:
                container.kill()
                return {
                    'success': False,
                    'error': 'Execution timeout',
                    'stdout': container.logs(stdout=True).decode(),
                    'stderr': container.logs(stderr=True).decode()
                }
            
            # Get logs
            stdout = container.logs(stdout=True).decode()
            stderr = container.logs(stderr=True).decode()
            
            # Check if chart was generated
            chart_path = Path(settings.charts_dir) / f"{chart_id}.png"
            chart_exists = chart_path.exists() and chart_path.stat().st_size > 0
            
            return {
                'success': exit_code == 0 and chart_exists,
                'exit_code': exit_code,
                'stdout': stdout,
                'stderr': stderr,
                'chart_path': str(chart_path) if chart_exists else None,
                'error': stderr if exit_code != 0 or not chart_exists else None
            }
            
        finally:
            try:
                container.remove()
            except:
                pass
    
    def _execute_locally(
        self,
        code: str,
        data_file_path: Path,
        chart_id: str
    ) -> Dict[str, Any]:
        """Fallback local execution (less secure, for development)"""
        import sys
        import io
        import os
        from contextlib import redirect_stdout, redirect_stderr
        
        # 1. Prepare the exact local path where the chart should be saved
        chart_filename = f"{chart_id}.png"
        chart_path = Path(settings.charts_dir).absolute() / chart_filename
        chart_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 2. Load data
        from backend.ingestion.loader import DataLoader
        df = DataLoader.load_file(data_file_path)
        
        # 3. THE FIX: Pass OUTPUT_FILE into the environment
        exec_globals = {
            'df': df,
            'OUTPUT_FILE': str(chart_path), # This fixes the NameError
            'pd': __import__('pandas'),
            'np': __import__('numpy'),
            'plt': __import__('matplotlib.pyplot'),
            'sns': __import__('seaborn')
        }
        
        stdout_capture = io.StringIO()
        stderr_capture = io.StringIO()
        
        try:
            # 4. If the LLM forgot to save, we append a safety line
            if 'plt.savefig' not in code:
                code += "\nplt.savefig(OUTPUT_FILE, bbox_inches='tight', dpi=150)"

            with redirect_stdout(stdout_capture), redirect_stderr(stderr_capture):
                exec(code, exec_globals)
            
            # 5. Verify the file actually exists on your local disk
            chart_exists = chart_path.exists() and chart_path.stat().st_size > 0
            
            return {
                'success': chart_exists,
                'stdout': stdout_capture.getvalue(),
                'stderr': stderr_capture.getvalue(),
                'chart_path': str(chart_path) if chart_exists else None,
                'error': None if chart_exists else 'Chart file not generated on disk'
            }
        except Exception as e:
            return {
                'success': False,
                'stdout': stdout_capture.getvalue(),
                'stderr': stderr_capture.getvalue(),
                'error': f"Runtime Error: {str(e)}"
            }
    
    def _attempt_fix_code(self, code: str, error: str) -> str:
        """Attempt to fix code based on error message"""
        # Simple fixes - in production, could use LLM to fix
        if 'NameError' in error or 'not defined' in error:
            # Add missing imports or variables
            if 'df' not in code.split('\n')[0:5]:
                code = "import pandas as pd\n" + code
        
        return code
