"""
LLM-based natural language explanation generator
"""
import json
from typing import Dict, Any, List
from backend.llm.client import LLMClient

from pathlib import Path
class ChartExplainer:
    """Generates natural language explanations for charts"""
    
    def __init__(self):
        self.client = LLMClient()
    
    def generate_explanations(
        self,
        metadata_list: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Generate explanations for charts
        
        Args:
            metadata_list: List of chart metadata dictionaries
            
        Returns:
            List of explanations with chart_id and text
        """
        explanations = []
        
        for metadata in metadata_list:
            explanation = self._generate_explanation(metadata)
            explanations.append({
                'chart_id': metadata['chart_id'],
                'explanation': explanation,
                'word_count': len(explanation.split())
            })
        
        return explanations
    
    def _generate_explanation(self, metadata: Dict[str, Any]) -> str:
        """Generate explanation for a single chart"""
        system_prompt = """You are a data communication expert. Write clear, concise explanations of data visualizations for non-technical audiences.

Rules:
1. Keep explanations to 1-2 sentences (under 40 words)
2. Use simple, everyday language
3. Focus on what the chart shows, not how it was made
4. Highlight key insights or patterns
5. Do not include specific numbers unless they are in the metadata
6. Make it engaging and easy to understand"""
        
        prompt = f"""Write a brief explanation (1-2 sentences, under 40 words) for this chart:

Title: {metadata.get('title', 'Chart')}
Chart Type: {metadata.get('chart_type', 'bar')}
Columns: {', '.join(metadata.get('columns', []))}
Description: {metadata.get('description', '')}

Write a clear, non-technical explanation of what this chart shows."""
        
        explanation = self.client.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.7,
            max_tokens=100
        )
        
        # Clean and validate
        explanation = explanation.strip().strip('"').strip("'")
        
        # Ensure word count
        word_count = len(explanation.split())
        if word_count > 40:
            # Truncate if too long
            words = explanation.split()[:40]
            explanation = ' '.join(words) + '...'
        
        return explanation
    
    def save_explanations(
        self,
        explanations: List[Dict[str, Any]],
        output_path: Path
    ) -> None:
        """Save explanations to JSON"""
        from pathlib import Path
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump({'explanations': explanations}, f, indent=2)
