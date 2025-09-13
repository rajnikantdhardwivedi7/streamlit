"""
Unit tests for knowledge base module
"""

import pytest
import tempfile
import os
import sqlite3

# Add src to path
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from knowledge_base import KnowledgeBase

class TestKnowledgeBase:
    """Test cases for KnowledgeBase class"""
    
    def setup_method(self):
        """Set up test fixtures"""
        # Create temporary database for testing
        self.temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
        self.temp_db.close()
        self.kb = KnowledgeBase(self.temp_db.name)
    
    def teardown_method(self):
        """Clean up test fixtures"""
        if os.path.exists(self.temp_db.name):
            os.unlink(self.temp_db.name)
    
    def test_database_initialization(self):
        """Test database initialization"""
        # Check that database file exists
        assert os.path.exists(self.temp_db.name)
        
        # Check that tables were created
        conn = sqlite3.connect(self.temp_db.name)
        cursor = conn.cursor()
        
        # Check incidents table
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='incidents'")
        assert cursor.fetchone() is not None
        
        # Check solutions table
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='solutions'")
        assert cursor.fetchone() is not None
        
        # Check historical_cases table
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='historical_cases'")
        assert cursor.fetchone() is not None
        
        conn.close()
    
    def test_add_incident(self):
        """Test adding incident to knowledge base"""
        incident_id = self.kb.add_incident(
            category='dependency_error',
            error_pattern='ModuleNotFoundError',
            description='Python module not found',
            solution='Install missing package',
            steps='1. Check requirements.txt\n2. Install package',
            prevention_tips='Always include dependencies',
            severity='medium'
        )
        
        assert isinstance(incident_id, int)
        assert incident_id > 0
        
        # Verify incident was added
        conn = sqlite3.connect(self.temp_db.name)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM incidents WHERE id = ?", (incident_id,))
        result = cursor.fetchone()
        
        assert result is not None
        assert result[1] == 'dependency_error'  # category
        assert result[2] == 'ModuleNotFoundError'  # error_pattern
        assert result[3] == 'Python module not found'  # description
        assert result[4] == 'Install missing package'  # solution
        
        conn.close()
    
    def test_add_solution(self):
        """Test adding solution to knowledge base"""
        # First add an incident
        incident_id = self.kb.add_incident(
            category='timeout',
            error_pattern='Connection timeout',
            description='Network timeout',
            solution='Increase timeout',
            severity='high'
        )
        
        # Add solution
        solution_id = self.kb.add_solution(
            incident_id=incident_id,
            solution_type='primary',
            solution_text='Increase timeout to 60 seconds',
            success_rate=0.8
        )
        
        assert isinstance(solution_id, int)
        assert solution_id > 0
        
        # Verify solution was added
        conn = sqlite3.connect(self.temp_db.name)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM solutions WHERE id = ?", (solution_id,))
        result = cursor.fetchone()
        
        assert result is not None
        assert result[1] == incident_id  # incident_id
        assert result[2] == 'primary'  # solution_type
        assert result[3] == 'Increase timeout to 60 seconds'  # solution_text
        assert result[4] == 0.8  # success_rate
        
        conn.close()
    
    def test_add_historical_case(self):
        """Test adding historical case"""
        case_id = self.kb.add_historical_case(
            error_message='ModuleNotFoundError: No module named requests',
            category='dependency_error',
            solution_applied='pip install requests',
            resolution_time=300,  # 5 minutes
            success=True
        )
        
        assert isinstance(case_id, int)
        assert case_id > 0
        
        # Verify case was added
        conn = sqlite3.connect(self.temp_db.name)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM historical_cases WHERE id = ?", (case_id,))
        result = cursor.fetchone()
        
        assert result is not None
        assert result[1] == 'ModuleNotFoundError: No module named requests'  # error_message
        assert result[2] == 'dependency_error'  # category
        assert result[3] == 'pip install requests'  # solution_applied
        assert result[4] == 300  # resolution_time
        assert result[5] == True  # success
        
        conn.close()
    
    def test_get_solutions_for_category(self):
        """Test getting solutions for specific category"""
        # Add test data
        incident_id = self.kb.add_incident(
            category='dependency_error',
            error_pattern='ModuleNotFoundError',
            description='Python module not found',
            solution='Install missing package',
            severity='medium'
        )
        
        self.kb.add_solution(
            incident_id=incident_id,
            solution_type='primary',
            solution_text='pip install <package_name>',
            success_rate=0.9
        )
        
        # Get solutions
        solutions = self.kb.get_solutions_for_category('dependency_error')
        
        assert isinstance(solutions, list)
        assert len(solutions) > 0
        
        solution = solutions[0]
        assert solution['category'] == 'dependency_error'
        assert solution['error_pattern'] == 'ModuleNotFoundError'
        assert 'solution_text' in solution
        assert 'success_rate' in solution
    
    def test_search_similar_incidents(self):
        """Test searching for similar incidents"""
        # Add test data
        incident_id = self.kb.add_incident(
            category='timeout',
            error_pattern='Connection timeout after 30 seconds',
            description='Network connection timeout',
            solution='Increase timeout settings',
            severity='high'
        )
        
        self.kb.add_solution(
            incident_id=incident_id,
            solution_type='primary',
            solution_text='Set timeout to 60 seconds',
            success_rate=0.8
        )
        
        # Search for similar incidents
        similar = self.kb.search_similar_incidents('timeout', limit=5)
        
        assert isinstance(similar, list)
        assert len(similar) > 0
        
        incident = similar[0]
        assert 'category' in incident
        assert 'error_pattern' in incident
        assert 'solution' in incident
    
    def test_get_top_solutions(self):
        """Test getting top solutions"""
        # Add test data with different success rates
        incident_id1 = self.kb.add_incident(
            category='dependency_error',
            error_pattern='ModuleNotFoundError',
            description='Python module not found',
            solution='Install missing package',
            severity='medium'
        )
        
        incident_id2 = self.kb.add_incident(
            category='timeout',
            error_pattern='Connection timeout',
            description='Network timeout',
            solution='Increase timeout',
            severity='high'
        )
        
        # Add solutions with different success rates
        self.kb.add_solution(incident_id1, 'primary', 'pip install <package>', 0.9)
        self.kb.add_solution(incident_id2, 'primary', 'increase timeout', 0.7)
        
        # Get top solutions
        top_solutions = self.kb.get_top_solutions(limit=10)
        
        assert isinstance(top_solutions, list)
        assert len(top_solutions) == 2
        
        # Check that solutions are ordered by success rate
        assert top_solutions[0]['success_rate'] >= top_solutions[1]['success_rate']
    
    def test_get_top_solutions_by_category(self):
        """Test getting top solutions for specific category"""
        # Add test data
        incident_id = self.kb.add_incident(
            category='dependency_error',
            error_pattern='ModuleNotFoundError',
            description='Python module not found',
            solution='Install missing package',
            severity='medium'
        )
        
        self.kb.add_solution(
            incident_id=incident_id,
            solution_type='primary',
            solution_text='pip install <package>',
            success_rate=0.9
        )
        
        # Get top solutions for category
        solutions = self.kb.get_top_solutions(category='dependency_error', limit=5)
        
        assert isinstance(solutions, list)
        assert len(solutions) > 0
        
        for solution in solutions:
            assert solution['category'] == 'dependency_error'
    
    def test_update_solution_usage(self):
        """Test updating solution usage statistics"""
        # Add test data
        incident_id = self.kb.add_incident(
            category='dependency_error',
            error_pattern='ModuleNotFoundError',
            description='Python module not found',
            solution='Install missing package',
            severity='medium'
        )
        
        solution_id = self.kb.add_solution(
            incident_id=incident_id,
            solution_type='primary',
            solution_text='pip install <package>',
            success_rate=0.8
        )
        
        # Update usage
        self.kb.update_solution_usage(solution_id, success=True)
        
        # Verify usage was updated
        conn = sqlite3.connect(self.temp_db.name)
        cursor = conn.cursor()
        cursor.execute("SELECT usage_count, success_rate FROM solutions WHERE id = ?", (solution_id,))
        result = cursor.fetchone()
        
        assert result[0] == 1  # usage_count
        assert result[1] > 0.8  # success_rate should be updated
        
        conn.close()
    
    def test_get_statistics(self):
        """Test getting knowledge base statistics"""
        # Add test data
        self.kb.add_incident(
            category='dependency_error',
            error_pattern='ModuleNotFoundError',
            description='Python module not found',
            solution='Install missing package',
            severity='medium'
        )
        
        self.kb.add_incident(
            category='timeout',
            error_pattern='Connection timeout',
            description='Network timeout',
            solution='Increase timeout',
            severity='high'
        )
        
        # Add solutions
        incident_id = self.kb.add_incident(
            category='config_issue',
            error_pattern='ConfigurationError',
            description='Invalid config',
            solution='Fix config',
            severity='medium'
        )
        
        self.kb.add_solution(
            incident_id=incident_id,
            solution_type='primary',
            solution_text='Fix configuration file',
            success_rate=0.7
        )
        
        # Add historical case
        self.kb.add_historical_case(
            error_message='Test error',
            category='dependency_error',
            success=True
        )
        
        # Get statistics
        stats = self.kb.get_statistics()
        
        assert isinstance(stats, dict)
        assert 'category_counts' in stats
        assert 'total_solutions' in stats
        assert 'average_success_rate' in stats
        assert 'total_historical_cases' in stats
        
        # Check values
        assert stats['total_solutions'] == 1
        assert stats['total_historical_cases'] == 1
        assert 'dependency_error' in stats['category_counts']
        assert 'timeout' in stats['category_counts']
        assert 'config_issue' in stats['category_counts']
    
    def test_populate_sample_data(self):
        """Test populating sample data"""
        self.kb.populate_sample_data()
        
        # Check that sample data was added
        stats = self.kb.get_statistics()
        
        assert stats['total_solutions'] > 0
        assert len(stats['category_counts']) > 0
        
        # Check that all expected categories are present
        expected_categories = ['dependency_error', 'timeout', 'syntax_bug', 'config_issue', 'infra_failure']
        for category in expected_categories:
            assert category in stats['category_counts']
    
    def test_empty_database_handling(self):
        """Test handling of empty database"""
        # Get solutions from empty database
        solutions = self.kb.get_solutions_for_category('nonexistent')
        assert solutions == []
        
        # Search similar incidents in empty database
        similar = self.kb.search_similar_incidents('test message')
        assert similar == []
        
        # Get top solutions from empty database
        top_solutions = self.kb.get_top_solutions()
        assert top_solutions == []
        
        # Get statistics from empty database
        stats = self.kb.get_statistics()
        assert stats['total_solutions'] == 0
        assert stats['total_historical_cases'] == 0
