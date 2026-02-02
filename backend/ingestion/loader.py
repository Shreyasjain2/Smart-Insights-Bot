"""
Data file loader - supports CSV, XLSX, SQLite, SQL
"""
import pandas as pd
import sqlalchemy as sa
from pathlib import Path
from typing import Union, Optional
import tempfile
import os


class DataLoader:
    """Loads data from various file formats"""
    
    SUPPORTED_EXTENSIONS = {'.csv', '.xlsx', '.xls', '.sqlite', '.db', '.sql'}
    
    @staticmethod
    def load_file(file_path: Union[str, Path]) -> pd.DataFrame:
        """
        Load data file based on extension
        
        Args:
            file_path: Path to the data file
            
        Returns:
            DataFrame with loaded data
            
        Raises:
            ValueError: If file format not supported or validation fails
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        extension = file_path.suffix.lower()
        
        if extension not in DataLoader.SUPPORTED_EXTENSIONS:
            raise ValueError(
                f"Unsupported file type: {extension}. "
                f"Supported: {DataLoader.SUPPORTED_EXTENSIONS}"
            )
        
        # Load based on extension
        if extension == '.csv':
            df = pd.read_csv(file_path)
        elif extension in {'.xlsx', '.xls'}:
            df = pd.read_excel(file_path)
        elif extension in {'.sqlite', '.db'}:
            df = DataLoader._load_sqlite(file_path)
        elif extension == '.sql':
            df = DataLoader._load_sql_dump(file_path)
        else:
            raise ValueError(f"Unsupported extension: {extension}")
        
        # Validate loaded data
        DataLoader._validate_dataframe(df)
        
        return df
    
    @staticmethod
    def _load_sqlite(file_path: Path, table_name: Optional[str] = None) -> pd.DataFrame:
        """Load data from SQLite database"""
        engine = sa.create_engine(f'sqlite:///{file_path}')
        
        # If table name not provided, get first table
        if table_name is None:
            inspector = sa.inspect(engine)
            tables = inspector.get_table_names()
            if not tables:
                raise ValueError("No tables found in SQLite database")
            table_name = tables[0]
        
        df = pd.read_sql_table(table_name, engine)
        return df
    
    @staticmethod
    def _load_sql_dump(file_path: Path) -> pd.DataFrame:
        """
        Load SQL dump file
        Note: This is a simplified implementation.
        For production, consider using a proper SQL parser.
        """
        # For now, raise error - SQL dump parsing is complex
        raise NotImplementedError(
            "SQL dump parsing not yet implemented. "
            "Please use SQLite database files (.sqlite, .db) instead."
        )
    
    @staticmethod
    def _validate_dataframe(df: pd.DataFrame) -> None:
        """Validate loaded dataframe"""
        if df.empty:
            raise ValueError("DataFrame is empty - no rows found")
        
        if len(df.columns) < 2:
            raise ValueError(
                f"DataFrame must have at least 2 columns. "
                f"Found: {len(df.columns)}"
            )
        
        # Check for reasonable row count (warn but don't fail)
        if len(df) > 1000000:
            import warnings
            warnings.warn(
                f"Large dataset detected: {len(df)} rows. "
                f"Processing may be slow."
            )
