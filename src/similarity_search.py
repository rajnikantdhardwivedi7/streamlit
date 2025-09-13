"""
Similarity Search Module for AI Incident Triage Assistant
Implements similarity search to match new errors with past cases
"""

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.decomposition import TruncatedSVD
import re
from typing import List, Dict, Tuple, Optional
import logging

class SimilaritySearch:
    """Find similar incidents using various similarity metrics"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.vectorizer = TfidfVectorizer(
            max_features=2000,
            stop_words='english',
            ngram_range=(1, 3),
            min_df=1,
            max_df=0.9
        )
        self.svd = TruncatedSVD(n_components=100, random_state=42)
        self.is_fitted = False
        self.historical_data = None
        self.tfidf_matrix = None
        self.svd_matrix = None
    
    def preprocess_text(self, text: str) -> str:
        """Clean and preprocess text for similarity matching"""
        if not isinstance(text, str):
            return ""
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove special characters but keep important ones
        text = re.sub(r'[^\w\s\-\.]', ' ', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Remove common log prefixes
        text = re.sub(r'^\w+\s+\d+\s+\d{2}:\d{2}:\d{2}\s+', '', text)  # Remove timestamp prefixes
        text = re.sub(r'^\[.*?\]\s*', '', text)  # Remove bracketed prefixes
        
        return text
    
    def fit(self, historical_data: pd.DataFrame):
        """Fit the similarity search on historical data"""
        if historical_data.empty:
            raise ValueError("Historical data cannot be empty")
        
        self.historical_data = historical_data.copy()
        
        # Preprocess all messages
        processed_messages = historical_data['message'].apply(self.preprocess_text)
        
        # Fit TF-IDF vectorizer
        self.tfidf_matrix = self.vectorizer.fit_transform(processed_messages)
        
        # Apply SVD for dimensionality reduction
        self.svd_matrix = self.svd.fit_transform(self.tfidf_matrix)
        
        self.is_fitted = True
        self.logger.info(f"Similarity search fitted on {len(historical_data)} historical cases")
    
    def find_similar(self, query_message: str, top_k: int = 5, 
                    min_similarity: float = 0.1) -> List[Dict]:
        """Find similar incidents to the query message"""
        if not self.is_fitted:
            raise ValueError("Similarity search must be fitted before finding similar incidents")
        
        # Preprocess query
        processed_query = self.preprocess_text(query_message)
        
        # Transform query using fitted vectorizer
        query_tfidf = self.vectorizer.transform([processed_query])
        query_svd = self.svd.transform(query_tfidf)
        
        # Calculate cosine similarity
        similarities = cosine_similarity(query_svd, self.svd_matrix).flatten()
        
        # Get top similar incidents
        top_indices = np.argsort(similarities)[::-1]
        
        similar_incidents = []
        for idx in top_indices[:top_k]:
            if similarities[idx] >= min_similarity:
                row = self.historical_data.iloc[idx]
                similar_incidents.append({
                    'index': int(idx),
                    'message': row['message'],
                    'category': row.get('category', 'unknown'),
                    'severity': row.get('severity', 'unknown'),
                    'source': row.get('source', 'unknown'),
                    'timestamp': row.get('timestamp', 'unknown'),
                    'similarity_score': float(similarities[idx]),
                    'raw_line': row.get('raw_line', row['message'])
                })
        
        return similar_incidents
    
    def find_similar_by_category(self, query_message: str, category: str, 
                               top_k: int = 5) -> List[Dict]:
        """Find similar incidents within a specific category"""
        if not self.is_fitted:
            raise ValueError("Similarity search must be fitted before finding similar incidents")
        
        # Filter historical data by category
        category_data = self.historical_data[
            self.historical_data.get('category', '') == category
        ]
        
        if category_data.empty:
            return []
        
        # Create a temporary vectorizer for this category
        temp_vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 2)
        )
        
        # Process category messages
        processed_messages = category_data['message'].apply(self.preprocess_text)
        category_matrix = temp_vectorizer.fit_transform(processed_messages)
        
        # Process query
        processed_query = self.preprocess_text(query_message)
        query_vector = temp_vectorizer.transform([processed_query])
        
        # Calculate similarities
        similarities = cosine_similarity(query_vector, category_matrix).flatten()
        
        # Get top similar incidents
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        similar_incidents = []
        for idx in top_indices:
            if similarities[idx] > 0.1:  # Minimum similarity threshold
                row = category_data.iloc[idx]
                similar_incidents.append({
                    'index': int(category_data.index[idx]),
                    'message': row['message'],
                    'category': row.get('category', 'unknown'),
                    'severity': row.get('severity', 'unknown'),
                    'source': row.get('source', 'unknown'),
                    'timestamp': row.get('timestamp', 'unknown'),
                    'similarity_score': float(similarities[idx]),
                    'raw_line': row.get('raw_line', row['message'])
                })
        
        return similar_incidents
    
    def get_most_common_patterns(self, category: str = None, top_k: int = 10) -> List[Dict]:
        """Get most common error patterns from historical data"""
        if not self.is_fitted:
            raise ValueError("Similarity search must be fitted before getting patterns")
        
        data = self.historical_data
        if category:
            data = data[data.get('category', '') == category]
        
        if data.empty:
            return []
        
        # Extract common patterns using TF-IDF
        processed_messages = data['message'].apply(self.preprocess_text)
        
        # Use a different vectorizer for pattern extraction
        pattern_vectorizer = TfidfVectorizer(
            max_features=100,
            stop_words='english',
            ngram_range=(1, 2),
            min_df=2
        )
        
        pattern_matrix = pattern_vectorizer.fit_transform(processed_messages)
        feature_names = pattern_vectorizer.get_feature_names_out()
        
        # Get mean TF-IDF scores for each feature
        mean_scores = np.mean(pattern_matrix.toarray(), axis=0)
        
        # Get top patterns
        top_pattern_indices = np.argsort(mean_scores)[::-1][:top_k]
        
        patterns = []
        for idx in top_pattern_indices:
            if mean_scores[idx] > 0:
                patterns.append({
                    'pattern': feature_names[idx],
                    'frequency': float(mean_scores[idx]),
                    'category': category or 'all'
                })
        
        return patterns
    
    def cluster_incidents(self, n_clusters: int = 5) -> Dict:
        """Cluster similar incidents using K-means"""
        if not self.is_fitted:
            raise ValueError("Similarity search must be fitted before clustering")
        
        from sklearn.cluster import KMeans
        
        # Use SVD reduced features for clustering
        kmeans = KMeans(n_clusters=n_clusters, random_state=42)
        cluster_labels = kmeans.fit_predict(self.svd_matrix)
        
        # Add cluster labels to historical data
        self.historical_data['cluster'] = cluster_labels
        
        # Get cluster statistics
        cluster_stats = {}
        for cluster_id in range(n_clusters):
            cluster_data = self.historical_data[self.historical_data['cluster'] == cluster_id]
            
            cluster_stats[cluster_id] = {
                'size': len(cluster_data),
                'categories': cluster_data.get('category', pd.Series()).value_counts().to_dict(),
                'common_patterns': self._get_cluster_patterns(cluster_data),
                'representative_message': self._get_representative_message(cluster_data)
            }
        
        return cluster_stats
    
    def _get_cluster_patterns(self, cluster_data: pd.DataFrame) -> List[str]:
        """Get common patterns in a cluster"""
        if cluster_data.empty:
            return []
        
        processed_messages = cluster_data['message'].apply(self.preprocess_text)
        
        # Simple pattern extraction using word frequency
        all_words = []
        for message in processed_messages:
            words = message.split()
            all_words.extend(words)
        
        from collections import Counter
        word_counts = Counter(all_words)
        
        # Return top 5 most common words (excluding very common ones)
        common_words = ['error', 'failed', 'timeout', 'connection', 'module']
        patterns = [word for word, count in word_counts.most_common(10) 
                   if word not in common_words and len(word) > 3]
        
        return patterns[:5]
    
    def _get_representative_message(self, cluster_data: pd.DataFrame) -> str:
        """Get a representative message for a cluster"""
        if cluster_data.empty:
            return ""
        
        # Return the message with median length (often most representative)
        message_lengths = cluster_data['message'].str.len()
        median_length = message_lengths.median()
        
        closest_idx = (message_lengths - median_length).abs().idxmin()
        return cluster_data.loc[closest_idx, 'message']
    
    def get_similarity_explanation(self, query_message: str, similar_incident: Dict) -> str:
        """Generate explanation for why incidents are similar"""
        query_words = set(self.preprocess_text(query_message).split())
        similar_words = set(self.preprocess_text(similar_incident['message']).split())
        
        common_words = query_words.intersection(similar_words)
        
        if common_words:
            explanation = f"Similar because both contain: {', '.join(list(common_words)[:5])}"
        else:
            explanation = f"Similar based on TF-IDF vector similarity (score: {similar_incident['similarity_score']:.3f})"
        
        return explanation
