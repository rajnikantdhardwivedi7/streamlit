"""
Log Parser Module for AI Incident Triage Assistant
Handles parsing of various log formats and extracting structured data
"""

import re
import json
import pandas as pd
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import logging

class LogParser:
    """Parse logs from various sources and extract structured information"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Common log patterns for different sources
        self.patterns = {
            'timestamp': [
                r'(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z?)',  # ISO format
                r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})',    # Standard format
                r'(\w{3} \d{2} \d{2}:\d{2}:\d{2})',          # Syslog format
            ],
            'severity': [
                r'(ERROR|FATAL|CRITICAL)',
                r'(WARN|WARNING)',
                r'(INFO)',
                r'(DEBUG)',
            ],
            'message': r'(?:ERROR|FATAL|CRITICAL|WARN|WARNING|INFO|DEBUG)[:\s]+(.+)'
        }
    
    def parse_json_logs(self, file_path: str) -> pd.DataFrame:
        """Parse JSON formatted logs"""
        try:
            with open(file_path, 'r') as f:
                logs = json.load(f)
            
            df = pd.DataFrame(logs)
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            return df
        except Exception as e:
            self.logger.error(f"Error parsing JSON logs: {e}")
            return pd.DataFrame()
    
    def parse_text_logs(self, file_path: str) -> pd.DataFrame:
        """Parse plain text logs using regex patterns"""
        logs = []
        
        try:
            with open(file_path, 'r') as f:
                for line_num, line in enumerate(f, 1):
                    parsed = self._parse_log_line(line.strip())
                    if parsed:
                        parsed['line_number'] = line_num
                        logs.append(parsed)
            
            if logs:
                df = pd.DataFrame(logs)
                df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
                return df
            else:
                return pd.DataFrame()
                
        except Exception as e:
            self.logger.error(f"Error parsing text logs: {e}")
            return pd.DataFrame()
    
    def _parse_log_line(self, line: str) -> Optional[Dict]:
        """Parse a single log line using regex patterns"""
        if not line:
            return None
        
        # Try to extract timestamp
        timestamp = None
        for pattern in self.patterns['timestamp']:
            match = re.search(pattern, line)
            if match:
                timestamp = match.group(1)
                break
        
        # Try to extract severity
        severity = 'INFO'  # Default
        for pattern in self.patterns['severity']:
            match = re.search(pattern, line, re.IGNORECASE)
            if match:
                severity = match.group(1).upper()
                break
        
        # Extract message (everything after severity)
        message_match = re.search(self.patterns['message'], line, re.IGNORECASE)
        if message_match:
            message = message_match.group(1).strip()
        else:
            message = line
        
        # Determine source based on content
        source = self._determine_source(line)
        
        return {
            'timestamp': timestamp or datetime.now().isoformat(),
            'severity': severity,
            'message': message,
            'source': source,
            'raw_line': line
        }
    
    def _determine_source(self, line: str) -> str:
        """Determine log source based on content patterns"""
        line_lower = line.lower()
        
        if any(keyword in line_lower for keyword in ['docker', 'container', 'k8s', 'kubernetes']):
            return 'container'
        elif any(keyword in line_lower for keyword in ['build', 'compile', 'make']):
            return 'build'
        elif any(keyword in line_lower for keyword in ['deploy', 'deployment']):
            return 'deploy'
        elif any(keyword in line_lower for keyword in ['database', 'db', 'sql']):
            return 'database'
        elif any(keyword in line_lower for keyword in ['api', 'http', 'rest']):
            return 'api'
        elif any(keyword in line_lower for keyword in ['config', 'configuration']):
            return 'config'
        else:
            return 'pipeline'
    
    def parse_logs(self, file_path: str, format_type: str = 'auto') -> pd.DataFrame:
        """Parse logs from file with automatic format detection"""
        if format_type == 'auto':
            if file_path.endswith('.json'):
                return self.parse_json_logs(file_path)
            else:
                return self.parse_text_logs(file_path)
        elif format_type == 'json':
            return self.parse_json_logs(file_path)
        elif format_type == 'text':
            return self.parse_text_logs(file_path)
        else:
            raise ValueError(f"Unsupported format type: {format_type}")
    
    def extract_error_patterns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Extract common error patterns from log messages"""
        if df.empty:
            return df
        
        # Add error pattern columns
        df['has_timeout'] = df['message'].str.contains('timeout|time out', case=False, na=False)
        df['has_connection'] = df['message'].str.contains('connection|connect', case=False, na=False)
        df['has_memory'] = df['message'].str.contains('memory|oom|out of memory', case=False, na=False)
        df['has_dependency'] = df['message'].str.contains('import|module|package|dependency', case=False, na=False)
        df['has_syntax'] = df['message'].str.contains('syntax|indentation|parse', case=False, na=False)
        df['has_config'] = df['message'].str.contains('config|configuration|setting', case=False, na=False)
        df['has_infra'] = df['message'].str.contains('infrastructure|node|pod|container', case=False, na=False)
        
        return df
    
    def get_error_summary(self, df: pd.DataFrame) -> Dict:
        """Generate summary statistics for error logs"""
        if df.empty:
            return {}
        
        error_df = df[df['severity'].isin(['ERROR', 'FATAL', 'CRITICAL'])]
        
        summary = {
            'total_errors': len(error_df),
            'severity_counts': df['severity'].value_counts().to_dict(),
            'source_counts': df['source'].value_counts().to_dict(),
            'error_patterns': {
                'timeout_errors': error_df['has_timeout'].sum(),
                'connection_errors': error_df['has_connection'].sum(),
                'memory_errors': error_df['has_memory'].sum(),
                'dependency_errors': error_df['has_dependency'].sum(),
                'syntax_errors': error_df['has_syntax'].sum(),
                'config_errors': error_df['has_config'].sum(),
                'infra_errors': error_df['has_infra'].sum(),
            }
        }
        
        return summary
