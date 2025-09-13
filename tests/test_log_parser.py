"""
Unit tests for log parser module
"""

import pytest
import pandas as pd
import json
import tempfile
import os
from datetime import datetime

# Add src to path
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from log_parser import LogParser

class TestLogParser:
    """Test cases for LogParser class"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.parser = LogParser()
        
        # Sample log data for testing
        self.sample_logs = [
            {
                "timestamp": "2024-01-15T10:30:45Z",
                "severity": "ERROR",
                "message": "ModuleNotFoundError: No module named 'requests'",
                "source": "pipeline",
                "category": "dependency_error"
            },
            {
                "timestamp": "2024-01-15T10:32:12Z",
                "severity": "WARN",
                "message": "Connection timeout after 30 seconds",
                "source": "build",
                "category": "timeout"
            }
        ]
    
    def test_parse_json_logs(self):
        """Test parsing JSON formatted logs"""
        # Create temporary JSON file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(self.sample_logs, f)
            temp_file = f.name
        
        try:
            # Parse logs
            result = self.parser.parse_json_logs(temp_file)
            
            # Assertions
            assert isinstance(result, pd.DataFrame)
            assert len(result) == 2
            assert 'timestamp' in result.columns
            assert 'severity' in result.columns
            assert 'message' in result.columns
            assert 'source' in result.columns
            assert 'category' in result.columns
            
            # Check data types
            assert pd.api.types.is_datetime64_any_dtype(result['timestamp'])
            
        finally:
            os.unlink(temp_file)
    
    def test_parse_text_logs(self):
        """Test parsing text formatted logs"""
        # Create temporary text file
        text_logs = [
            "2024-01-15 10:30:45 ERROR: ModuleNotFoundError: No module named 'requests'",
            "2024-01-15 10:32:12 WARN: Connection timeout after 30 seconds",
            "INFO: Application started successfully"
        ]
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.log', delete=False) as f:
            f.write('\n'.join(text_logs))
            temp_file = f.name
        
        try:
            # Parse logs
            result = self.parser.parse_text_logs(temp_file)
            
            # Assertions
            assert isinstance(result, pd.DataFrame)
            assert len(result) == 3
            assert 'timestamp' in result.columns
            assert 'severity' in result.columns
            assert 'message' in result.columns
            assert 'source' in result.columns
            
        finally:
            os.unlink(temp_file)
    
    def test_parse_log_line(self):
        """Test parsing individual log lines"""
        test_cases = [
            {
                'input': "2024-01-15 10:30:45 ERROR: ModuleNotFoundError: No module named 'requests'",
                'expected_severity': 'ERROR',
                'expected_message_contains': 'ModuleNotFoundError'
            },
            {
                'input': "WARN: Connection timeout after 30 seconds",
                'expected_severity': 'WARN',
                'expected_message_contains': 'timeout'
            },
            {
                'input': "INFO: Application started successfully",
                'expected_severity': 'INFO',
                'expected_message_contains': 'started'
            }
        ]
        
        for case in test_cases:
            result = self.parser._parse_log_line(case['input'])
            
            assert result is not None
            assert result['severity'] == case['expected_severity']
            assert case['expected_message_contains'] in result['message']
            assert 'timestamp' in result
            assert 'source' in result
    
    def test_determine_source(self):
        """Test source determination logic"""
        test_cases = [
            ("Docker container crashed", "container"),
            ("Build process failed", "build"),
            ("Deployment completed", "deploy"),
            ("Database connection error", "database"),
            ("API request failed", "api"),
            ("Configuration error", "config"),
            ("Unknown error message", "pipeline")
        ]
        
        for message, expected_source in test_cases:
            result = self.parser._determine_source(message)
            assert result == expected_source
    
    def test_extract_error_patterns(self):
        """Test error pattern extraction"""
        # Create test DataFrame
        test_data = pd.DataFrame([
            {
                'message': 'Connection timeout after 30 seconds',
                'severity': 'ERROR'
            },
            {
                'message': 'ModuleNotFoundError: No module named requests',
                'severity': 'ERROR'
            },
            {
                'message': 'Memory usage exceeded limit',
                'severity': 'ERROR'
            }
        ])
        
        result = self.parser.extract_error_patterns(test_data)
        
        # Check that pattern columns were added
        pattern_columns = [
            'has_timeout', 'has_connection', 'has_memory',
            'has_dependency', 'has_syntax', 'has_config', 'has_infra'
        ]
        
        for col in pattern_columns:
            assert col in result.columns
        
        # Check specific patterns
        assert result.iloc[0]['has_timeout'] == True
        assert result.iloc[1]['has_dependency'] == True
        assert result.iloc[2]['has_memory'] == True
    
    def test_get_error_summary(self):
        """Test error summary generation"""
        # Create test DataFrame with error patterns
        test_data = pd.DataFrame([
            {
                'message': 'Connection timeout',
                'severity': 'ERROR',
                'source': 'api',
                'has_timeout': True,
                'has_connection': True,
                'has_memory': False,
                'has_dependency': False,
                'has_syntax': False,
                'has_config': False,
                'has_infra': False
            },
            {
                'message': 'Module not found',
                'severity': 'ERROR',
                'source': 'build',
                'has_timeout': False,
                'has_connection': False,
                'has_memory': False,
                'has_dependency': True,
                'has_syntax': False,
                'has_config': False,
                'has_infra': False
            }
        ])
        
        summary = self.parser.get_error_summary(test_data)
        
        # Check summary structure
        assert 'total_errors' in summary
        assert 'severity_counts' in summary
        assert 'source_counts' in summary
        assert 'error_patterns' in summary
        
        # Check values
        assert summary['total_errors'] == 2
        assert summary['severity_counts']['ERROR'] == 2
        assert summary['error_patterns']['timeout_errors'] == 1
        assert summary['error_patterns']['dependency_errors'] == 1
    
    def test_parse_logs_auto_detection(self):
        """Test automatic format detection"""
        # Test JSON file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(self.sample_logs, f)
            json_file = f.name
        
        try:
            result = self.parser.parse_logs(json_file, format_type='auto')
            assert isinstance(result, pd.DataFrame)
            assert len(result) == 2
        finally:
            os.unlink(json_file)
        
        # Test text file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.log', delete=False) as f:
            f.write("ERROR: Test message")
            text_file = f.name
        
        try:
            result = self.parser.parse_logs(text_file, format_type='auto')
            assert isinstance(result, pd.DataFrame)
            assert len(result) == 1
        finally:
            os.unlink(text_file)
    
    def test_empty_data_handling(self):
        """Test handling of empty data"""
        # Test with empty JSON file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump([], f)
            empty_file = f.name
        
        try:
            result = self.parser.parse_json_logs(empty_file)
            assert isinstance(result, pd.DataFrame)
            assert len(result) == 0
        finally:
            os.unlink(empty_file)
        
        # Test with empty text file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.log', delete=False) as f:
            f.write("")
            empty_file = f.name
        
        try:
            result = self.parser.parse_text_logs(empty_file)
            assert isinstance(result, pd.DataFrame)
            assert len(result) == 0
        finally:
            os.unlink(empty_file)
    
    def test_invalid_input_handling(self):
        """Test handling of invalid input"""
        # Test with non-existent file
        result = self.parser.parse_json_logs("non_existent_file.json")
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 0
        
        # Test with invalid JSON
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write("invalid json content")
            invalid_file = f.name
        
        try:
            result = self.parser.parse_json_logs(invalid_file)
            assert isinstance(result, pd.DataFrame)
            assert len(result) == 0
        finally:
            os.unlink(invalid_file)
