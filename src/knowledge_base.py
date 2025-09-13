"""
Knowledge Base Module for AI Incident Triage Assistant
Manages SQLite database with common fixes and solutions
"""

import sqlite3
import json
import pandas as pd
from typing import Dict, List, Optional, Tuple
import logging
from datetime import datetime

class KnowledgeBase:
    """Manage knowledge base of incident fixes and solutions"""
    
    def __init__(self, db_path: str = "kb/incident_kb.db"):
        self.db_path = db_path
        self.logger = logging.getLogger(__name__)
        self._init_database()
    
    def _init_database(self):
        """Initialize SQLite database with required tables"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create incidents table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS incidents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    category TEXT NOT NULL,
                    error_pattern TEXT NOT NULL,
                    description TEXT,
                    solution TEXT NOT NULL,
                    steps TEXT,
                    prevention_tips TEXT,
                    severity TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create solutions table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS solutions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    incident_id INTEGER,
                    solution_type TEXT NOT NULL,
                    solution_text TEXT NOT NULL,
                    success_rate REAL DEFAULT 0.0,
                    usage_count INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (incident_id) REFERENCES incidents (id)
                )
            ''')
            
            # Create historical_cases table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS historical_cases (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    error_message TEXT NOT NULL,
                    category TEXT NOT NULL,
                    solution_applied TEXT,
                    resolution_time INTEGER,
                    success BOOLEAN,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.commit()
            conn.close()
            
            self.logger.info("Knowledge base initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Error initializing knowledge base: {e}")
            raise
    
    def add_incident(self, category: str, error_pattern: str, description: str, 
                    solution: str, steps: str = "", prevention_tips: str = "", 
                    severity: str = "medium") -> int:
        """Add a new incident type to the knowledge base"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO incidents (category, error_pattern, description, solution, 
                                    steps, prevention_tips, severity)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (category, error_pattern, description, solution, 
                  steps, prevention_tips, severity))
            
            incident_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            self.logger.info(f"Added incident: {category} - {error_pattern}")
            return incident_id
            
        except Exception as e:
            self.logger.error(f"Error adding incident: {e}")
            raise
    
    def add_solution(self, incident_id: int, solution_type: str, solution_text: str, 
                    success_rate: float = 0.0) -> int:
        """Add a solution for an incident"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO solutions (incident_id, solution_type, solution_text, success_rate)
                VALUES (?, ?, ?, ?)
            ''', (incident_id, solution_type, solution_text, success_rate))
            
            solution_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            return solution_id
            
        except Exception as e:
            self.logger.error(f"Error adding solution: {e}")
            raise
    
    def add_historical_case(self, error_message: str, category: str, 
                          solution_applied: str = "", resolution_time: int = 0, 
                          success: bool = True) -> int:
        """Add a historical case for learning"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO historical_cases (error_message, category, solution_applied, 
                                            resolution_time, success)
                VALUES (?, ?, ?, ?, ?)
            ''', (error_message, category, solution_applied, resolution_time, success))
            
            case_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            return case_id
            
        except Exception as e:
            self.logger.error(f"Error adding historical case: {e}")
            raise
    
    def get_solutions_for_category(self, category: str) -> List[Dict]:
        """Get all solutions for a specific incident category"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT i.*, s.solution_type, s.solution_text, s.success_rate, s.usage_count
                FROM incidents i
                LEFT JOIN solutions s ON i.id = s.incident_id
                WHERE i.category = ?
                ORDER BY s.success_rate DESC, s.usage_count DESC
            ''', (category,))
            
            results = cursor.fetchall()
            conn.close()
            
            solutions = []
            for row in results:
                solutions.append({
                    'incident_id': row[0],
                    'category': row[1],
                    'error_pattern': row[2],
                    'description': row[3],
                    'solution': row[4],
                    'steps': row[5],
                    'prevention_tips': row[6],
                    'severity': row[7],
                    'solution_type': row[9],
                    'solution_text': row[10],
                    'success_rate': row[11],
                    'usage_count': row[12]
                })
            
            return solutions
            
        except Exception as e:
            self.logger.error(f"Error getting solutions: {e}")
            return []
    
    def search_similar_incidents(self, error_message: str, limit: int = 5) -> List[Dict]:
        """Search for similar incidents based on error message"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Simple text search - in production, you'd use more sophisticated NLP
            cursor.execute('''
                SELECT i.*, s.solution_text, s.success_rate
                FROM incidents i
                LEFT JOIN solutions s ON i.id = s.incident_id
                WHERE i.error_pattern LIKE ? OR i.description LIKE ?
                ORDER BY s.success_rate DESC
                LIMIT ?
            ''', (f'%{error_message}%', f'%{error_message}%', limit))
            
            results = cursor.fetchall()
            conn.close()
            
            incidents = []
            for row in results:
                incidents.append({
                    'incident_id': row[0],
                    'category': row[1],
                    'error_pattern': row[2],
                    'description': row[3],
                    'solution': row[4],
                    'steps': row[5],
                    'prevention_tips': row[6],
                    'severity': row[7],
                    'solution_text': row[9],
                    'success_rate': row[10]
                })
            
            return incidents
            
        except Exception as e:
            self.logger.error(f"Error searching incidents: {e}")
            return []
    
    def get_top_solutions(self, category: str = None, limit: int = 10) -> List[Dict]:
        """Get top solutions by success rate and usage"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            if category:
                cursor.execute('''
                    SELECT i.category, i.error_pattern, s.solution_text, 
                           s.success_rate, s.usage_count
                    FROM incidents i
                    JOIN solutions s ON i.id = s.incident_id
                    WHERE i.category = ?
                    ORDER BY s.success_rate DESC, s.usage_count DESC
                    LIMIT ?
                ''', (category, limit))
            else:
                cursor.execute('''
                    SELECT i.category, i.error_pattern, s.solution_text, 
                           s.success_rate, s.usage_count
                    FROM incidents i
                    JOIN solutions s ON i.id = s.incident_id
                    ORDER BY s.success_rate DESC, s.usage_count DESC
                    LIMIT ?
                ''', (limit,))
            
            results = cursor.fetchall()
            conn.close()
            
            solutions = []
            for row in results:
                solutions.append({
                    'category': row[0],
                    'error_pattern': row[1],
                    'solution_text': row[2],
                    'success_rate': row[3],
                    'usage_count': row[4]
                })
            
            return solutions
            
        except Exception as e:
            self.logger.error(f"Error getting top solutions: {e}")
            return []
    
    def update_solution_usage(self, solution_id: int, success: bool = True):
        """Update solution usage statistics"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Update usage count
            cursor.execute('''
                UPDATE solutions 
                SET usage_count = usage_count + 1
                WHERE id = ?
            ''', (solution_id,))
            
            # Update success rate (simple moving average)
            if success:
                cursor.execute('''
                    UPDATE solutions 
                    SET success_rate = (success_rate * usage_count + 1.0) / (usage_count + 1)
                    WHERE id = ?
                ''', (solution_id,))
            else:
                cursor.execute('''
                    UPDATE solutions 
                    SET success_rate = (success_rate * usage_count) / (usage_count + 1)
                    WHERE id = ?
                ''', (solution_id,))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            self.logger.error(f"Error updating solution usage: {e}")
    
    def get_statistics(self) -> Dict:
        """Get knowledge base statistics"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get incident counts by category
            cursor.execute('''
                SELECT category, COUNT(*) as count
                FROM incidents
                GROUP BY category
            ''')
            category_counts = dict(cursor.fetchall())
            
            # Get total solutions
            cursor.execute('SELECT COUNT(*) FROM solutions')
            total_solutions = cursor.fetchone()[0]
            
            # Get average success rate
            cursor.execute('SELECT AVG(success_rate) FROM solutions')
            avg_success_rate = cursor.fetchone()[0] or 0.0
            
            # Get total historical cases
            cursor.execute('SELECT COUNT(*) FROM historical_cases')
            total_cases = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                'category_counts': category_counts,
                'total_solutions': total_solutions,
                'average_success_rate': float(avg_success_rate),
                'total_historical_cases': total_cases
            }
            
        except Exception as e:
            self.logger.error(f"Error getting statistics: {e}")
            return {}
    
    def populate_sample_data(self):
        """Populate knowledge base with sample incident data"""
        sample_incidents = [
            {
                'category': 'dependency_error',
                'error_pattern': 'ModuleNotFoundError',
                'description': 'Python module not found during import',
                'solution': 'Install missing package using pip',
                'steps': '1. Check if package is installed\n2. Install using: pip install <package_name>\n3. Verify installation',
                'prevention_tips': 'Always include all dependencies in requirements.txt',
                'severity': 'medium'
            },
            {
                'category': 'timeout',
                'error_pattern': 'Connection timeout',
                'description': 'Network connection times out',
                'solution': 'Increase timeout settings or check network connectivity',
                'steps': '1. Check network connection\n2. Increase timeout value\n3. Retry with exponential backoff',
                'prevention_tips': 'Implement proper retry logic and circuit breakers',
                'severity': 'high'
            },
            {
                'category': 'syntax_bug',
                'error_pattern': 'SyntaxError',
                'description': 'Python syntax error in code',
                'solution': 'Fix syntax error in code',
                'steps': '1. Check line mentioned in error\n2. Verify indentation\n3. Check for missing colons or brackets',
                'prevention_tips': 'Use linters and code formatters',
                'severity': 'low'
            },
            {
                'category': 'config_issue',
                'error_pattern': 'ConfigurationError',
                'description': 'Invalid or missing configuration',
                'solution': 'Fix configuration file or environment variables',
                'steps': '1. Check configuration file format\n2. Verify required fields\n3. Check environment variables',
                'prevention_tips': 'Use configuration validation and default values',
                'severity': 'medium'
            },
            {
                'category': 'infra_failure',
                'error_pattern': 'Infrastructure failure',
                'description': 'Infrastructure component failure',
                'solution': 'Check infrastructure health and restart services',
                'steps': '1. Check system resources\n2. Restart affected services\n3. Scale resources if needed',
                'prevention_tips': 'Implement monitoring and auto-scaling',
                'severity': 'critical'
            }
        ]
        
        for incident in sample_incidents:
            incident_id = self.add_incident(**incident)
            # Add a sample solution for each incident
            self.add_solution(incident_id, 'primary', incident['solution'], 0.8)
        
        self.logger.info("Sample data populated successfully")
