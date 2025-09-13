"""
Main Application Module for AI Incident Triage Assistant
Integrates all components for end-to-end incident triage
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
import logging
import json
from datetime import datetime
import os

from .log_parser import LogParser
from .incident_classifier import IncidentClassifier
from .knowledge_base import KnowledgeBase
from .similarity_search import SimilaritySearch

class IncidentTriageApp:
    """Main application class that orchestrates all components"""
    
    def __init__(self, kb_path: str = "kb/incident_kb.db"):
        self.logger = logging.getLogger(__name__)
        
        # Initialize components
        self.log_parser = LogParser()
        self.classifier = IncidentClassifier()
        self.knowledge_base = KnowledgeBase(kb_path)
        self.similarity_search = SimilaritySearch()
        
        # Application state
        self.is_initialized = False
        self.historical_data = None
        
    def initialize(self, sample_data_path: str = "data/sample_logs.json"):
        """Initialize the application with sample data"""
        try:
            # Load and parse sample data
            self.historical_data = self.log_parser.parse_json_logs(sample_data_path)
            
            if self.historical_data.empty:
                raise ValueError("No data loaded from sample file")
            
            # Extract error patterns
            self.historical_data = self.log_parser.extract_error_patterns(self.historical_data)
            
            # Initialize knowledge base with sample data
            self.knowledge_base.populate_sample_data()
            
            # Train the classifier
            training_results = self.classifier.train(self.historical_data)
            self.logger.info(f"Classifier trained with accuracy: {training_results['accuracy']:.3f}")
            
            # Fit similarity search
            self.similarity_search.fit(self.historical_data)
            
            self.is_initialized = True
            self.logger.info("Application initialized successfully")
            
            return {
                'status': 'success',
                'training_accuracy': training_results['accuracy'],
                'data_points': len(self.historical_data),
                'categories': self.historical_data['category'].unique().tolist()
            }
            
        except Exception as e:
            self.logger.error(f"Error initializing application: {e}")
            return {'status': 'error', 'message': str(e)}
    
    def analyze_new_logs(self, log_data: List[Dict]) -> List[Dict]:
        """Analyze new log entries and provide incident triage"""
        if not self.is_initialized:
            raise ValueError("Application must be initialized before analyzing logs")
        
        results = []
        
        for log_entry in log_data:
            try:
                # Parse the log entry
                parsed_log = self.log_parser._parse_log_line(log_entry.get('message', ''))
                if not parsed_log:
                    continue
                
                # Extract error patterns
                log_df = pd.DataFrame([parsed_log])
                log_df = self.log_parser.extract_error_patterns(log_df)
                
                # Classify the incident
                prediction = self.classifier.predict_single(
                    parsed_log['message'],
                    {
                        'has_timeout': log_df.iloc[0].get('has_timeout', False),
                        'has_connection': log_df.iloc[0].get('has_connection', False),
                        'has_memory': log_df.iloc[0].get('has_memory', False),
                        'has_dependency': log_df.iloc[0].get('has_dependency', False),
                        'has_syntax': log_df.iloc[0].get('has_syntax', False),
                        'has_config': log_df.iloc[0].get('has_config', False),
                        'has_infra': log_df.iloc[0].get('has_infra', False),
                    }
                )
                
                # Find similar historical incidents
                similar_incidents = self.similarity_search.find_similar(
                    parsed_log['message'], top_k=3
                )
                
                # Get suggested solutions
                solutions = self.knowledge_base.get_solutions_for_category(
                    prediction['predicted_category']
                )
                
                # Get similar incidents with solutions
                similar_solutions = []
                for similar in similar_incidents:
                    similar_sol = self.knowledge_base.search_similar_incidents(
                        similar['message'], limit=2
                    )
                    similar_solutions.extend(similar_sol)
                
                # Compile results
                result = {
                    'original_log': log_entry,
                    'parsed_log': parsed_log,
                    'prediction': prediction,
                    'similar_incidents': similar_incidents,
                    'suggested_solutions': solutions[:3],  # Top 3 solutions
                    'similar_solutions': similar_solutions[:3],  # Top 3 similar solutions
                    'confidence': prediction['confidence'],
                    'recommended_action': self._get_recommended_action(prediction, solutions)
                }
                
                results.append(result)
                
            except Exception as e:
                self.logger.error(f"Error analyzing log entry: {e}")
                results.append({
                    'original_log': log_entry,
                    'error': str(e),
                    'status': 'failed'
                })
        
        return results
    
    def _get_recommended_action(self, prediction: Dict, solutions: List[Dict]) -> str:
        """Generate recommended action based on prediction and solutions"""
        category = prediction['predicted_category']
        confidence = prediction['confidence']
        
        if confidence < 0.5:
            return "Low confidence prediction - manual review recommended"
        
        if not solutions:
            return f"No specific solutions found for {category} - check general troubleshooting guides"
        
        # Get the most successful solution
        best_solution = max(solutions, key=lambda x: x.get('success_rate', 0))
        
        if best_solution.get('success_rate', 0) > 0.7:
            return f"High success rate solution available: {best_solution.get('solution_text', 'N/A')}"
        else:
            return f"Try suggested solution: {best_solution.get('solution_text', 'N/A')}"
    
    def get_dashboard_data(self) -> Dict:
        """Get data for dashboard display"""
        if not self.is_initialized:
            return {}
        
        # Get error summary
        error_summary = self.log_parser.get_error_summary(self.historical_data)
        
        # Get knowledge base statistics
        kb_stats = self.knowledge_base.get_statistics()
        
        # Get recent incidents (last 24 hours if timestamp available)
        recent_incidents = self.historical_data.copy()
        if 'timestamp' in recent_incidents.columns:
            recent_incidents = recent_incidents.sort_values('timestamp', ascending=False)
        
        # Get top solutions
        top_solutions = self.knowledge_base.get_top_solutions(limit=5)
        
        # Get common patterns
        common_patterns = self.similarity_search.get_most_common_patterns(top_k=10)
        
        return {
            'error_summary': error_summary,
            'kb_statistics': kb_stats,
            'recent_incidents': recent_incidents.head(10).to_dict('records'),
            'top_solutions': top_solutions,
            'common_patterns': common_patterns,
            'total_incidents': len(self.historical_data),
            'categories': self.historical_data['category'].value_counts().to_dict()
        }
    
    def add_historical_case(self, error_message: str, category: str, 
                          solution_applied: str = "", success: bool = True):
        """Add a new historical case for learning"""
        try:
            case_id = self.knowledge_base.add_historical_case(
                error_message, category, solution_applied, success=success
            )
            
            # Update the historical data for similarity search
            new_case = pd.DataFrame([{
                'message': error_message,
                'category': category,
                'timestamp': datetime.now().isoformat(),
                'source': 'manual_entry'
            }])
            
            if self.historical_data is not None:
                self.historical_data = pd.concat([self.historical_data, new_case], ignore_index=True)
                # Refit similarity search with new data
                self.similarity_search.fit(self.historical_data)
            
            self.logger.info(f"Added historical case: {case_id}")
            return case_id
            
        except Exception as e:
            self.logger.error(f"Error adding historical case: {e}")
            raise
    
    def export_analysis_report(self, analysis_results: List[Dict], 
                             output_path: str = "analysis_report.json"):
        """Export analysis results to JSON file"""
        try:
            # Convert datetime objects to strings for JSON serialization
            def convert_datetime(obj):
                if isinstance(obj, datetime):
                    return obj.isoformat()
                elif isinstance(obj, np.datetime64):
                    return pd.to_datetime(obj).isoformat()
                return obj
            
            # Clean the results for JSON export
            clean_results = []
            for result in analysis_results:
                clean_result = {}
                for key, value in result.items():
                    if isinstance(value, dict):
                        clean_result[key] = {k: convert_datetime(v) for k, v in value.items()}
                    elif isinstance(value, list):
                        clean_result[key] = [convert_datetime(item) if isinstance(item, (datetime, np.datetime64)) else item for item in value]
                    else:
                        clean_result[key] = convert_datetime(value)
                clean_results.append(clean_result)
            
            with open(output_path, 'w') as f:
                json.dump(clean_results, f, indent=2, default=str)
            
            self.logger.info(f"Analysis report exported to {output_path}")
            return output_path
            
        except Exception as e:
            self.logger.error(f"Error exporting analysis report: {e}")
            raise
    
    def get_model_performance(self) -> Dict:
        """Get model performance metrics"""
        if not self.is_initialized:
            return {}
        
        # This would typically involve cross-validation or holdout testing
        # For now, return basic statistics
        return {
            'is_trained': self.classifier.is_trained,
            'categories': self.classifier.categories,
            'total_training_samples': len(self.historical_data) if self.historical_data is not None else 0,
            'feature_count': len(self.classifier.vectorizer.get_feature_names_out()) if self.classifier.is_trained else 0
        }
