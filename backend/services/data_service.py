import pandas as pd
import sqlite3
import json
import os
from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)

class DataService:
    def __init__(self):
        self.data_dir = os.path.join(os.path.dirname(__file__), '../../data')
        os.makedirs(self.data_dir, exist_ok=True)
    
    def create_sqlite_from_synthetic_data(self, synthetic_data: Dict, dashboard_id: int) -> str:
        """Create SQLite database from synthetic data"""
        db_path = os.path.join(self.data_dir, f'dashboard_{dashboard_id}.db')
        
        conn = sqlite3.connect(db_path)
        
        for table_name, sql_statements in synthetic_data.items():
            # Create table from first INSERT statement structure
            if sql_statements:
                first_stmt = sql_statements[0]
                # Extract table structure (simplified for demo)
                conn.execute(f"DROP TABLE IF EXISTS {table_name}")
                
                # Execute all INSERT statements
                for stmt in sql_statements:
                    try:
                        conn.execute(stmt)
                    except Exception as e:
                        logger.error(f"Error executing SQL: {stmt[:50]}... Error: {e}")
        
        conn.commit()
        conn.close()
        
        logger.info(f"Created SQLite database: {db_path}")
        return db_path
    
    def get_dashboard_data(self, dashboard_id: int) -> Dict:
        """Get data files associated with a dashboard"""
        db_path = os.path.join(self.data_dir, f'dashboard_{dashboard_id}.db')
        
        if os.path.exists(db_path):
            return {
                'sqlite_file': db_path,
                'size_mb': os.path.getsize(db_path) / 1024 / 1024
            }
        
        return {}