"""
Chart metadata management
"""
import json
from pathlib import Path
from typing import Dict, Any, List


class ChartMetadata:
    """Manages chart metadata"""
    
    @staticmethod
    def create_metadata(
        chart_id: str,
        chart_path: Path,
        insight: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Create metadata for a chart"""
        return {
            'chart_id': chart_id,
            'file_path': str(chart_path),
            'title': insight.get('title', 'Untitled Chart'),
            'chart_type': insight.get('chart_type', 'unknown'),
            'columns': insight.get('columns', []),
            'aggregation': insight.get('aggregation'),
            'description': insight.get('description', '')
        }
    
    @staticmethod
    def save_metadata(metadata_list: List[Dict[str, Any]], output_path: Path) -> None:
        """Save metadata list to JSON"""
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump({'charts': metadata_list}, f, indent=2)
    
    @staticmethod
    def load_metadata(metadata_path: Path) -> List[Dict[str, Any]]:
        """Load metadata from JSON"""
        metadata_path = Path(metadata_path)
        if not metadata_path.exists():
            return []
        
        with open(metadata_path, 'r') as f:
            data = json.load(f)
            return data.get('charts', [])
