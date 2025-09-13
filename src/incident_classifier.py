"""
Incident Classification Module for AI Incident Triage Assistant
Uses NLP techniques to classify log messages into incident categories
"""

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score
from sklearn.preprocessing import LabelEncoder
import joblib
import re
from typing import Dict, List, Tuple, Optional
import logging

class IncidentClassifier:
    """Classify log messages into incident categories using NLP techniques"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 2),
            min_df=2,
            max_df=0.8
        )
        self.classifier = RandomForestClassifier(
            n_estimators=100,
            random_state=42,
            max_depth=10
        )
        self.label_encoder = LabelEncoder()
        self.is_trained = False
        
        # Define incident categories
        self.categories = [
            'dependency_error',
            'timeout',
            'syntax_bug', 
            'config_issue',
            'infra_failure'
        ]
    
    def preprocess_text(self, text: str) -> str:
        """Clean and preprocess text for better classification"""
        if not isinstance(text, str):
            return ""
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove special characters but keep important ones
        text = re.sub(r'[^\w\s\-\.]', ' ', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def extract_features(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """Extract features from log messages"""
        # Preprocess messages
        messages = df['message'].apply(self.preprocess_text)
        
        # Add error pattern features
        features = []
        for _, row in df.iterrows():
            feature_vector = [
                int(row.get('has_timeout', False)),
                int(row.get('has_connection', False)),
                int(row.get('has_memory', False)),
                int(row.get('has_dependency', False)),
                int(row.get('has_syntax', False)),
                int(row.get('has_config', False)),
                int(row.get('has_infra', False)),
            ]
            features.append(feature_vector)
        
        # TF-IDF features
        tfidf_features = self.vectorizer.fit_transform(messages).toarray()
        
        # Combine features
        pattern_features = np.array(features)
        combined_features = np.hstack([tfidf_features, pattern_features])
        
        return combined_features, messages
    
    def train(self, df: pd.DataFrame) -> Dict:
        """Train the incident classification model"""
        if df.empty or 'category' not in df.columns:
            raise ValueError("Training data must contain 'category' column")
        
        self.logger.info("Starting model training...")
        
        # Extract features
        X, messages = self.extract_features(df)
        
        # Prepare labels
        y = df['category'].values
        y_encoded = self.label_encoder.fit_transform(y)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
        )
        
        # Train classifier
        self.classifier.fit(X_train, y_train)
        
        # Evaluate model
        y_pred = self.classifier.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        # Generate classification report
        y_test_labels = self.label_encoder.inverse_transform(y_test)
        y_pred_labels = self.label_encoder.inverse_transform(y_pred)
        
        report = classification_report(
            y_test_labels, y_pred_labels, 
            target_names=self.categories,
            output_dict=True
        )
        
        self.is_trained = True
        
        self.logger.info(f"Model training completed. Accuracy: {accuracy:.3f}")
        
        return {
            'accuracy': accuracy,
            'classification_report': report,
            'feature_importance': self._get_feature_importance()
        }
    
    def predict(self, messages: List[str], additional_features: Optional[List[Dict]] = None) -> List[Dict]:
        """Predict incident categories for new messages"""
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        # Create DataFrame for prediction
        pred_df = pd.DataFrame({'message': messages})
        
        # Add additional features if provided
        if additional_features:
            for i, features in enumerate(additional_features):
                for key, value in features.items():
                    pred_df.loc[i, key] = value
        
        # Extract features
        X, _ = self.extract_features(pred_df)
        
        # Make predictions
        predictions = self.classifier.predict(X)
        probabilities = self.classifier.predict_proba(X)
        
        # Convert predictions back to labels
        predicted_labels = self.label_encoder.inverse_transform(predictions)
        
        # Prepare results
        results = []
        for i, (label, probs) in enumerate(zip(predicted_labels, probabilities)):
            confidence = max(probs)
            results.append({
                'message': messages[i],
                'predicted_category': label,
                'confidence': float(confidence),
                'all_probabilities': {
                    cat: float(prob) for cat, prob in zip(
                        self.label_encoder.classes_, probs
                    )
                }
            })
        
        return results
    
    def predict_single(self, message: str, additional_features: Optional[Dict] = None) -> Dict:
        """Predict incident category for a single message"""
        return self.predict([message], [additional_features] if additional_features else None)[0]
    
    def _get_feature_importance(self) -> Dict:
        """Get feature importance from the trained model"""
        if not self.is_trained:
            return {}
        
        # Get feature names
        feature_names = []
        
        # TF-IDF feature names
        tfidf_features = self.vectorizer.get_feature_names_out()
        feature_names.extend(tfidf_features)
        
        # Pattern feature names
        pattern_features = [
            'has_timeout', 'has_connection', 'has_memory', 
            'has_dependency', 'has_syntax', 'has_config', 'has_infra'
        ]
        feature_names.extend(pattern_features)
        
        # Get importance scores
        importance_scores = self.classifier.feature_importances_
        
        # Create importance dictionary
        importance_dict = dict(zip(feature_names, importance_scores))
        
        # Sort by importance
        sorted_importance = dict(sorted(
            importance_dict.items(), 
            key=lambda x: x[1], 
            reverse=True
        ))
        
        return sorted_importance
    
    def save_model(self, filepath: str):
        """Save the trained model to disk"""
        if not self.is_trained:
            raise ValueError("No trained model to save")
        
        model_data = {
            'vectorizer': self.vectorizer,
            'classifier': self.classifier,
            'label_encoder': self.label_encoder,
            'categories': self.categories
        }
        
        joblib.dump(model_data, filepath)
        self.logger.info(f"Model saved to {filepath}")
    
    def load_model(self, filepath: str):
        """Load a trained model from disk"""
        try:
            model_data = joblib.load(filepath)
            
            self.vectorizer = model_data['vectorizer']
            self.classifier = model_data['classifier']
            self.label_encoder = model_data['label_encoder']
            self.categories = model_data['categories']
            self.is_trained = True
            
            self.logger.info(f"Model loaded from {filepath}")
        except Exception as e:
            self.logger.error(f"Error loading model: {e}")
            raise
    
    def get_similar_incidents(self, message: str, historical_data: pd.DataFrame, 
                            top_k: int = 5) -> List[Dict]:
        """Find similar historical incidents using TF-IDF similarity"""
        if historical_data.empty:
            return []
        
        # Preprocess the query message
        query_text = self.preprocess_text(message)
        
        # Get TF-IDF vectors for historical data
        historical_messages = historical_data['message'].apply(self.preprocess_text)
        all_messages = list(historical_messages) + [query_text]
        
        # Fit vectorizer on all messages
        vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
        tfidf_matrix = vectorizer.fit_transform(all_messages)
        
        # Calculate cosine similarity
        query_vector = tfidf_matrix[-1]  # Last vector is the query
        historical_vectors = tfidf_matrix[:-1]  # All except last
        
        from sklearn.metrics.pairwise import cosine_similarity
        similarities = cosine_similarity(query_vector, historical_vectors).flatten()
        
        # Get top similar incidents
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        similar_incidents = []
        for idx in top_indices:
            if similarities[idx] > 0.1:  # Only include reasonably similar incidents
                similar_incidents.append({
                    'message': historical_data.iloc[idx]['message'],
                    'category': historical_data.iloc[idx].get('category', 'unknown'),
                    'similarity_score': float(similarities[idx]),
                    'timestamp': historical_data.iloc[idx].get('timestamp', 'unknown')
                })
        
        return similar_incidents
