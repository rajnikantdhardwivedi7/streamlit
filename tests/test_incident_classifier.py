"""
Unit tests for incident classifier module
"""

import pytest
import pandas as pd
import numpy as np
import tempfile
import os

# Add src to path
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from incident_classifier import IncidentClassifier

class TestIncidentClassifier:
    """Test cases for IncidentClassifier class"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.classifier = IncidentClassifier()
        
        # Sample training data
        self.training_data = pd.DataFrame([
            {
                'message': 'ModuleNotFoundError: No module named requests',
                'category': 'dependency_error',
                'has_timeout': False,
                'has_connection': False,
                'has_memory': False,
                'has_dependency': True,
                'has_syntax': False,
                'has_config': False,
                'has_infra': False
            },
            {
                'message': 'Connection timeout after 30 seconds',
                'category': 'timeout',
                'has_timeout': True,
                'has_connection': True,
                'has_memory': False,
                'has_dependency': False,
                'has_syntax': False,
                'has_config': False,
                'has_infra': False
            },
            {
                'message': 'SyntaxError: invalid syntax at line 45',
                'category': 'syntax_bug',
                'has_timeout': False,
                'has_connection': False,
                'has_memory': False,
                'has_dependency': False,
                'has_syntax': True,
                'has_config': False,
                'has_infra': False
            },
            {
                'message': 'ConfigurationError: Invalid API key format',
                'category': 'config_issue',
                'has_timeout': False,
                'has_connection': False,
                'has_memory': False,
                'has_dependency': False,
                'has_syntax': False,
                'has_config': True,
                'has_infra': False
            },
            {
                'message': 'Infrastructure failure: Kubernetes pod crashed',
                'category': 'infra_failure',
                'has_timeout': False,
                'has_connection': False,
                'has_memory': False,
                'has_dependency': False,
                'has_syntax': False,
                'has_config': False,
                'has_infra': True
            }
        ])
    
    def test_preprocess_text(self):
        """Test text preprocessing"""
        test_cases = [
            {
                'input': 'ERROR: ModuleNotFoundError: No module named "requests"',
                'expected_contains': ['error', 'modulenotfounderror', 'module', 'named', 'requests']
            },
            {
                'input': 'Connection timeout after 30 seconds!!!',
                'expected_contains': ['connection', 'timeout', 'after', '30', 'seconds']
            },
            {
                'input': '',
                'expected_contains': []
            },
            {
                'input': None,
                'expected_contains': []
            }
        ]
        
        for case in test_cases:
            result = self.classifier.preprocess_text(case['input'])
            
            if case['expected_contains']:
                for expected in case['expected_contains']:
                    assert expected in result
            else:
                assert result == ""
    
    def test_extract_features(self):
        """Test feature extraction"""
        X, messages = self.classifier.extract_features(self.training_data)
        
        # Check that features were extracted
        assert isinstance(X, np.ndarray)
        assert len(X) == len(self.training_data)
        assert X.shape[1] > 0  # Should have features
        
        # Check that messages were preprocessed
        assert len(messages) == len(self.training_data)
        assert all(isinstance(msg, str) for msg in messages)
    
    def test_train(self):
        """Test model training"""
        result = self.classifier.train(self.training_data)
        
        # Check training results
        assert 'accuracy' in result
        assert 'classification_report' in result
        assert 'feature_importance' in result
        
        # Check that model is trained
        assert self.classifier.is_trained == True
        assert hasattr(self.classifier, 'vectorizer')
        assert hasattr(self.classifier, 'classifier')
        assert hasattr(self.classifier, 'label_encoder')
        
        # Check accuracy is reasonable
        assert 0 <= result['accuracy'] <= 1
    
    def test_predict_single(self):
        """Test single prediction"""
        # Train the model first
        self.classifier.train(self.training_data)
        
        # Test prediction
        test_message = "ModuleNotFoundError: No module named pandas"
        result = self.classifier.predict_single(test_message)
        
        # Check result structure
        assert 'message' in result
        assert 'predicted_category' in result
        assert 'confidence' in result
        assert 'all_probabilities' in result
        
        # Check values
        assert result['message'] == test_message
        assert result['predicted_category'] in self.classifier.categories
        assert 0 <= result['confidence'] <= 1
        assert isinstance(result['all_probabilities'], dict)
    
    def test_predict_multiple(self):
        """Test multiple predictions"""
        # Train the model first
        self.classifier.train(self.training_data)
        
        # Test predictions
        test_messages = [
            "Connection timeout after 60 seconds",
            "SyntaxError: unexpected indent",
            "ConfigurationError: Missing environment variable"
        ]
        
        results = self.classifier.predict(test_messages)
        
        # Check results
        assert len(results) == len(test_messages)
        
        for i, result in enumerate(results):
            assert result['message'] == test_messages[i]
            assert result['predicted_category'] in self.classifier.categories
            assert 0 <= result['confidence'] <= 1
    
    def test_predict_with_additional_features(self):
        """Test prediction with additional features"""
        # Train the model first
        self.classifier.train(self.training_data)
        
        # Test with additional features
        additional_features = {
            'has_timeout': True,
            'has_connection': True,
            'has_memory': False,
            'has_dependency': False,
            'has_syntax': False,
            'has_config': False,
            'has_infra': False
        }
        
        result = self.classifier.predict_single(
            "Connection timeout", 
            additional_features
        )
        
        assert result['predicted_category'] in self.classifier.categories
        assert 0 <= result['confidence'] <= 1
    
    def test_get_similar_incidents(self):
        """Test finding similar incidents"""
        # Train the model first
        self.classifier.train(self.training_data)
        
        # Test similarity search
        query_message = "ModuleNotFoundError: No module named numpy"
        similar = self.classifier.get_similar_incidents(
            query_message, 
            self.training_data, 
            top_k=3
        )
        
        # Check results
        assert isinstance(similar, list)
        assert len(similar) <= 3
        
        for incident in similar:
            assert 'message' in incident
            assert 'category' in incident
            assert 'similarity_score' in incident
            assert 0 <= incident['similarity_score'] <= 1
    
    def test_save_and_load_model(self):
        """Test model saving and loading"""
        # Train the model first
        self.classifier.train(self.training_data)
        
        # Save model
        with tempfile.NamedTemporaryFile(suffix='.pkl', delete=False) as f:
            model_path = f.name
        
        try:
            self.classifier.save_model(model_path)
            assert os.path.exists(model_path)
            
            # Create new classifier and load model
            new_classifier = IncidentClassifier()
            new_classifier.load_model(model_path)
            
            # Check that model is loaded
            assert new_classifier.is_trained == True
            assert hasattr(new_classifier, 'vectorizer')
            assert hasattr(new_classifier, 'classifier')
            assert hasattr(new_classifier, 'label_encoder')
            
            # Test prediction with loaded model
            result = new_classifier.predict_single("Test message")
            assert 'predicted_category' in result
            
        finally:
            if os.path.exists(model_path):
                os.unlink(model_path)
    
    def test_feature_importance(self):
        """Test feature importance extraction"""
        # Train the model first
        self.classifier.train(self.training_data)
        
        importance = self.classifier._get_feature_importance()
        
        # Check that importance was calculated
        assert isinstance(importance, dict)
        assert len(importance) > 0
        
        # Check that importance values are reasonable
        for feature, score in importance.items():
            assert isinstance(feature, str)
            assert 0 <= score <= 1
    
    def test_empty_training_data(self):
        """Test handling of empty training data"""
        empty_data = pd.DataFrame()
        
        with pytest.raises(ValueError):
            self.classifier.train(empty_data)
    
    def test_missing_category_column(self):
        """Test handling of missing category column"""
        data_without_category = self.training_data.drop(columns=['category'])
        
        with pytest.raises(ValueError):
            self.classifier.train(data_without_category)
    
    def test_predict_without_training(self):
        """Test prediction without training"""
        with pytest.raises(ValueError):
            self.classifier.predict_single("Test message")
    
    def test_save_model_without_training(self):
        """Test saving model without training"""
        with tempfile.NamedTemporaryFile(suffix='.pkl', delete=False) as f:
            model_path = f.name
        
        try:
            with pytest.raises(ValueError):
                self.classifier.save_model(model_path)
        finally:
            if os.path.exists(model_path):
                os.unlink(model_path)
    
    def test_categories_property(self):
        """Test categories property"""
        expected_categories = [
            'dependency_error',
            'timeout',
            'syntax_bug',
            'config_issue',
            'infra_failure'
        ]
        
        assert self.classifier.categories == expected_categories
