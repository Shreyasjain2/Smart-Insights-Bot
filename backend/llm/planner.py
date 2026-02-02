"""
LLM-based insight planning - identifies insights and chart types
"""
import json
from pathlib import Path
from typing import Dict, Any, List
from backend.llm.client import LLMClient


class InsightPlanner:
    """Uses LLM to plan insights and chart types"""
    
    SUPPORTED_CHART_TYPES = [
        'bar', 'line', 'scatter', 'histogram', 'box', 'violin',
        'heatmap', 'pie', 'area', 'count'
    ]
    
    def __init__(self):
        self.client = LLMClient()
    
    def plan_insights(self, schema: Dict[str, Any]) -> Dict[str, Any]:
        """
        Plan insights and charts based on schema metadata
        
        Args:
            schema: Schema dictionary from profiling
            
        Returns:
            Dictionary with planned charts and insights
        """
        # Prepare metadata (no actual data)
        metadata = {
            'num_rows': schema['num_rows'],
            'num_columns': schema['num_columns'],
            'columns': [
                {
                    'name': col['name'],
                    'dtype': col['dtype'],
                    'role': col['role'],
                    'null_percentage': col['null_percentage'],
                    'unique_count': col['unique_count']
                }
                for col in schema['columns']
            ]
        }
        
        system_prompt = """You are a data analysis expert. Analyze the provided data schema and suggest insightful visualizations.
        
Rules:
1. Identify 6-8 key insights that would be valuable
2. For each insight, suggest an appropriate chart type
3. Map specific columns to each chart
4. Consider aggregations (mean, sum, count) where appropriate
5. Only use supported chart types: bar, line, scatter, histogram, box, violin, heatmap, pie, area, count

Output format (JSON):
{
  "insights": [
    {
      "id": "insight_1",
      "title": "Chart title",
      "chart_type": "bar",
      "columns": ["column1", "column2"],
      "aggregation": "mean",
      "description": "What this chart shows"
    }
  ]
}"""
        
        prompt = f"""Analyze this data schema and suggest visualizations:

{json.dumps(metadata, indent=2)}

Generate a plan with 6-8 insights and their corresponding chart specifications."""
        
        try:
            plan = self.client.generate_json(
                prompt=prompt,
                system_prompt=system_prompt
            )
            
            # Validate and clean plan
            plan = self._validate_plan(plan, schema)
            
            return plan
        except Exception as e:
            # Fallback plan if LLM fails
            return self._generate_fallback_plan(schema)
    
    def _validate_plan(self, plan: Dict[str, Any], schema: Dict[str, Any]) -> Dict[str, Any]:
        """Validate chart plan against schema"""
        valid_insights = []
        column_names = {col['name'] for col in schema['columns']}
        
        if 'insights' not in plan:
            plan['insights'] = []
        
        for insight in plan['insights']:
            # Validate chart type
            if insight.get('chart_type') not in self.SUPPORTED_CHART_TYPES:
                continue
            
            # Validate columns exist
            insight_cols = insight.get('columns', [])
            if not all(col in column_names for col in insight_cols):
                continue
            
            valid_insights.append(insight)
        
        plan['insights'] = valid_insights
        return plan
    
    def _generate_fallback_plan(self, schema: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a simple fallback plan"""
        insights = []
        columns = schema['columns']
        
        # Find numerical and categorical columns
        numerical_cols = [c['name'] for c in columns if c['role'] == 'numerical']
        categorical_cols = [c['name'] for c in columns if c['role'] == 'categorical']
        
        # Generate basic charts
        if numerical_cols and categorical_cols:
            insights.append({
                'id': 'insight_1',
                'title': f'Average {numerical_cols[0]} by {categorical_cols[0]}',
                'chart_type': 'bar',
                'columns': [categorical_cols[0], numerical_cols[0]],
                'aggregation': 'mean',
                'description': f'Comparison of {numerical_cols[0]} across {categorical_cols[0]}'
            })
        
        if len(numerical_cols) >= 2:
            insights.append({
                'id': 'insight_2',
                'title': f'{numerical_cols[0]} vs {numerical_cols[1]}',
                'chart_type': 'scatter',
                'columns': numerical_cols[:2],
                'aggregation': None,
                'description': f'Relationship between {numerical_cols[0]} and {numerical_cols[1]}'
            })
        
        if numerical_cols:
            insights.append({
                'id': 'insight_3',
                'title': f'Distribution of {numerical_cols[0]}',
                'chart_type': 'histogram',
                'columns': [numerical_cols[0]],
                'aggregation': None,
                'description': f'Distribution analysis of {numerical_cols[0]}'
            })
        
        return {'insights': insights}
    
    def save_plan(self, plan: Dict[str, Any], output_path: Path) -> None:
        """Save chart plan to JSON"""
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(plan, f, indent=2)
