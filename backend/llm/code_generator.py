"""
LLM-based chart code generation
"""
import json
from typing import Dict, Any
from backend.llm.client import LLMClient


class ChartCodeGenerator:
    """Generates matplotlib/seaborn chart code using LLM"""
    
    FORBIDDEN_IMPORTS = ['os', 'sys', 'subprocess', 'shutil', 'glob']
    FORBIDDEN_PATTERNS = [
        'open(', 'read(', 'write(', 'pd.read_', 'pd.read_csv',
        'pd.read_excel', '__import__', 'eval(', 'exec('
    ]
    
    def __init__(self):
        self.client = LLMClient()
    
    def generate_chart_code(
        self,
        insight: Dict[str, Any],
        chart_id: str
    ) -> str:
        """
        Generate Python code for a chart
        
        Args:
            insight: Insight dictionary with chart specifications
            chart_id: Unique identifier for this chart
            
        Returns:
            Python code string
        """
        system_prompt = """You are a Python code generator for data visualization.
Generate matplotlib/seaborn code that:
1. Uses a DataFrame named 'df' (already loaded)
2. Creates ONE plot
3. Saves to /app/charts/{chart_id}.png
4. Uses only matplotlib and seaborn
5. NO file I/O except saving the chart
6. NO os/sys/subprocess imports
7. NO reading data files

Code requirements:
- Import only: matplotlib.pyplot, seaborn, pandas (as pd), numpy (as np)
- One plot per file
- Save with: plt.savefig(f'/app/charts/{chart_id}.png', dpi=150, bbox_inches='tight')
- Always call plt.close() at the end"""
        
        prompt = f"""Generate Python code for this chart:

Chart Type: {insight.get('chart_type', 'bar')}
Columns: {insight.get('columns', [])}
Aggregation: {insight.get('aggregation', None)}
Title: {insight.get('title', 'Chart')}

The DataFrame 'df' is already loaded. Generate code that creates this visualization."""
        
        code = self.client.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.3,
            max_tokens=1500
        )
        
        # Clean and validate code
        code = self._clean_code(code, chart_id)
        self._validate_code(code)
        
        return code
    
    def _clean_code(self, code: str, chart_id: str) -> str:
        """Forcefully cleans code to use the injected OUTPUT_FILE variable"""
        # Remove markdown blocks
        if '```python' in code:
            code = code.split('```python')[1]
        if '```' in code:
            code = code.split('```')[0]

        lines = code.split('\n')
        cleaned_lines = []
        
        # Safety: Ensure column names in code match a trimmed version of the CSV
        cleaned_lines.append("import pandas as pd")
        cleaned_lines.append("df.columns = [c.strip() for c in df.columns]")

        for line in lines:
            # FIX: If the line tries to save, replace the entire line
            if 'plt.savefig' in line:
                cleaned_lines.append(f"plt.savefig(OUTPUT_FILE, dpi=150, bbox_inches='tight')")
            # FIX: Remove Seaborn orientation errors
            elif 'sns.' in line and 'orient=' in line:
                import re
                new_line = re.sub(r",\s*orient=['\"].*?['\"]", "", line)
                cleaned_lines.append(new_line)
            else:
                cleaned_lines.append(line)

        code = '\n'.join(cleaned_lines)
        
        # Add close() to prevent memory leaks
        if 'plt.close()' not in code:
            code += '\nplt.close()\n'
            
        return code.strip()
    
    def _validate_code(self, code: str) -> None:
        """Validate code doesn't contain forbidden patterns"""
        code_lower = code.lower()
        
        # Check forbidden imports
        for forbidden in self.FORBIDDEN_IMPORTS:
            if f'import {forbidden}' in code_lower or f'from {forbidden}' in code_lower:
                raise ValueError(f"Forbidden import detected: {forbidden}")
        
        # Check forbidden patterns
        for pattern in self.FORBIDDEN_PATTERNS:
            if pattern in code_lower:
                raise ValueError(f"Forbidden pattern detected: {pattern}")
        
        # Must contain savefig
        if 'savefig' not in code_lower:
            raise ValueError("Code must save the chart using plt.savefig()")
