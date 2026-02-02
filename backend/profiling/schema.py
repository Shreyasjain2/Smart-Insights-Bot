"""
Schema extraction and data profiling
"""
import pandas as pd
import json
from pathlib import Path
from typing import Dict, List, Any, Optional
import numpy as np


class SchemaExtractor:
    """Extracts schema and metadata from DataFrame"""
    
    COLUMN_ROLES = {
        'categorical': ['object', 'category', 'bool'],
        'numerical': ['int64', 'int32', 'float64', 'float32'],
        'datetime': ['datetime64[ns]', 'datetime64']
    }
    
    @staticmethod
    def extract_schema(df: pd.DataFrame, max_sample_rows: int = 10) -> Dict[str, Any]:
        """
        Extract comprehensive schema from DataFrame
        
        Args:
            df: DataFrame to analyze
            max_sample_rows: Maximum number of sample rows to include
            
        Returns:
            Dictionary with schema information
        """
        schema = {
            'num_rows': len(df),
            'num_columns': len(df.columns),
            'columns': []
        }
        
        for col in df.columns:
            col_info = SchemaExtractor._analyze_column(df, col)
            schema['columns'].append(col_info)
        
        # Add sample rows
        schema['sample_rows'] = SchemaExtractor._get_sample_rows(df, max_sample_rows)
        
        return schema
    
    @staticmethod
    def _analyze_column(df: pd.DataFrame, col: str) -> Dict[str, Any]:
        """Analyze a single column"""
        col_info = {
            'name': col,
            'dtype': str(df[col].dtype),
            'null_count': int(df[col].isna().sum()),
            'null_percentage': float(df[col].isna().sum() / len(df) * 100),
            'unique_count': int(df[col].nunique()),
            'role': SchemaExtractor._detect_column_role(df[col])
        }
        
        # Add type-specific statistics
        if col_info['role'] == 'numerical':
            col_info['min'] = float(df[col].min()) if not df[col].isna().all() else None
            col_info['max'] = float(df[col].max()) if not df[col].isna().all() else None
            col_info['mean'] = float(df[col].mean()) if not df[col].isna().all() else None
            col_info['std'] = float(df[col].std()) if not df[col].isna().all() else None
        elif col_info['role'] == 'datetime':
            try:
                pd_col = pd.to_datetime(df[col], errors='coerce')
                col_info['min'] = str(pd_col.min()) if not pd_col.isna().all() else None
                col_info['max'] = str(pd_col.max()) if not pd_col.isna().all() else None
            except:
                pass
        
        return col_info
    
    @staticmethod
    def _detect_column_role(series: pd.Series) -> str:
        """Detect column role (categorical, numerical, datetime)"""
        dtype_str = str(series.dtype)
        
        # Check datetime
        if dtype_str in SchemaExtractor.COLUMN_ROLES['datetime']:
            return 'datetime'
        
        # Check numerical
        if dtype_str in SchemaExtractor.COLUMN_ROLES['numerical']:
            return 'numerical'
        
        # Check categorical (low cardinality object types)
        if dtype_str in SchemaExtractor.COLUMN_ROLES['categorical']:
            # If unique count is low relative to total, it's categorical
            if series.nunique() / len(series) < 0.5:
                return 'categorical'
            return 'categorical'  # Default for object types
        
        return 'categorical'  # Default
    
    @staticmethod
    def _get_sample_rows(df: pd.DataFrame, max_rows: int = 10) -> List[Dict[str, Any]]:
        """Get sample rows from DataFrame"""
        sample_df = df.head(max_rows)
        # Convert to dict, handling NaN values
        sample_rows = []
        for _, row in sample_df.iterrows():
            row_dict = {}
            for col in df.columns:
                val = row[col]
                if pd.isna(val):
                    row_dict[col] = None
                elif isinstance(val, (np.integer, np.floating)):
                    row_dict[col] = float(val)
                else:
                    row_dict[col] = str(val)
            sample_rows.append(row_dict)
        return sample_rows
    
    @staticmethod
    def save_schema(schema: Dict[str, Any], output_path: Path) -> None:
        """Save schema to JSON file"""
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(schema, f, indent=2, default=str)
