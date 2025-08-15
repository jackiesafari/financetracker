import re
import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from typing import List, Dict, Optional, Tuple
import os

class TransactionCategorizer:
    def __init__(self):
        self.model_pipeline = None
        self.label_encoder = None
        self.is_trained = False
        
        # Predefined categories based on common spending patterns
        self.default_categories = {
            'food': ['restaurant', 'cafe', 'fast food', 'grocery', 'market', 'food', 'dining', 'pizza', 'coffee', 'bar'],
            'transportation': ['gas', 'fuel', 'uber', 'lyft', 'taxi', 'metro', 'bus', 'parking', 'toll', 'car wash'],
            'shopping': ['amazon', 'target', 'walmart', 'store', 'shop', 'retail', 'mall', 'clothing', 'electronics'],
            'entertainment': ['movie', 'cinema', 'netflix', 'spotify', 'game', 'concert', 'theater', 'amusement'],
            'utilities': ['electric', 'water', 'gas', 'internet', 'phone', 'cable', 'utility', 'power', 'energy'],
            'healthcare': ['hospital', 'doctor', 'pharmacy', 'medical', 'health', 'dentist', 'clinic', 'insurance'],
            'finance': ['bank', 'atm', 'fee', 'interest', 'loan', 'mortgage', 'insurance', 'investment', 'credit'],
            'income': ['salary', 'paycheck', 'deposit', 'refund', 'cashback', 'dividend', 'bonus', 'payment'],
            'other': ['misc', 'other', 'unknown', 'transfer', 'cash', 'withdrawal', 'check']
        }
        
        # Rule-based patterns for quick categorization
        self.category_patterns = self._build_category_patterns()

    def _build_category_patterns(self) -> Dict[str, List[str]]:
        """Build regex patterns for each category"""
        patterns = {}
        for category, keywords in self.default_categories.items():
            # Create regex patterns from keywords
            patterns[category] = [rf'\b{keyword}\b' for keyword in keywords]
        return patterns

    def _preprocess_description(self, description: str) -> str:
        """Clean and preprocess transaction description"""
        if not description:
            return ""
        
        # Convert to lowercase
        text = description.lower()
        
        # Remove special characters but keep spaces
        text = re.sub(r'[^\w\s]', ' ', text)
        
        # Remove extra spaces
        text = ' '.join(text.split())
        
        return text

    def categorize_by_rules(self, description: str) -> Optional[str]:
        """Quick rule-based categorization using keyword matching"""
        processed_desc = self._preprocess_description(description)
        
        # Score each category
        category_scores = {}
        for category, patterns in self.category_patterns.items():
            score = 0
            for pattern in patterns:
                if re.search(pattern, processed_desc, re.IGNORECASE):
                    score += 1
            if score > 0:
                category_scores[category] = score
        
        # Return category with highest score
        if category_scores:
            return max(category_scores, key=category_scores.get)
        
        return None

    def train_model(self, transactions: List[Dict]) -> Dict:
        """Train ML model on labeled transaction data"""
        if len(transactions) < 10:
            return {
                'success': False,
                'message': 'Need at least 10 labeled transactions to train model',
                'rule_based_available': True
            }
        
        # Prepare training data
        df = pd.DataFrame(transactions)
        
        if 'description' not in df.columns or 'category' not in df.columns:
            return {
                'success': False,
                'message': 'Training data must have description and category columns'
            }
        
        # Remove rows with missing data
        df = df.dropna(subset=['description', 'category'])
        
        if len(df) < 10:
            return {
                'success': False,
                'message': 'Not enough valid training data after cleaning'
            }
        
        # Preprocess descriptions
        X = [self._preprocess_description(desc) for desc in df['description']]
        y = df['category'].values
        
        # Encode labels
        self.label_encoder = LabelEncoder()
        y_encoded = self.label_encoder.fit_transform(y)
        
        # Create and train pipeline
        self.model_pipeline = Pipeline([
            ('tfidf', TfidfVectorizer(
                max_features=1000,
                ngram_range=(1, 2),
                stop_words='english',
                min_df=2
            )),
            ('classifier', RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                random_state=42
            ))
        ])
        
        # Split data for validation
        if len(df) > 20:
            X_train, X_test, y_train, y_test = train_test_split(
                X, y_encoded, test_size=0.2, random_state=42
            )
            
            # Train model
            self.model_pipeline.fit(X_train, y_train)
            
            # Calculate accuracy
            accuracy = self.model_pipeline.score(X_test, y_test)
        else:
            # Use all data for training if dataset is small
            self.model_pipeline.fit(X, y_encoded)
            accuracy = None
        
        self.is_trained = True
        
        return {
            'success': True,
            'message': f'Model trained successfully on {len(df)} transactions',
            'accuracy': accuracy,
            'categories': list(self.label_encoder.classes_),
            'training_size': len(df)
        }

    def predict_category(self, description: str) -> Dict:
        """Predict category for a transaction description"""
        # First try rule-based approach
        rule_category = self.categorize_by_rules(description)
        
        # If we have a trained model, use it too
        ml_category = None
        confidence = 0.0
        
        if self.is_trained and self.model_pipeline and self.label_encoder:
            try:
                processed_desc = self._preprocess_description(description)
                prediction_proba = self.model_pipeline.predict_proba([processed_desc])[0]
                prediction = self.model_pipeline.predict([processed_desc])[0]
                
                ml_category = self.label_encoder.inverse_transform([prediction])[0]
                confidence = max(prediction_proba)
                
            except Exception as e:
                print(f"ML prediction error: {e}")
        
        # Choose final prediction
        final_category = None
        method = None
        
        if ml_category and confidence > 0.6:  # High confidence ML prediction
            final_category = ml_category
            method = 'machine_learning'
        elif rule_category:  # Rule-based prediction
            final_category = rule_category
            method = 'rule_based'
        elif ml_category:  # Low confidence ML prediction as fallback
            final_category = ml_category
            method = 'machine_learning_low_confidence'
        else:
            final_category = 'other'
            method = 'default'
        
        return {
            'category': final_category,
            'confidence': confidence,
            'method': method,
            'alternatives': {
                'rule_based': rule_category,
                'ml_based': ml_category
            }
        }

    def bulk_categorize(self, transactions: List[Dict]) -> List[Dict]:
        """Categorize multiple transactions"""
        categorized = []
        
        for transaction in transactions:
            description = transaction.get('description', '')
            prediction = self.predict_category(description)
            
            # Add category info to transaction
            enhanced_transaction = transaction.copy()
            enhanced_transaction.update({
                'predicted_category': prediction['category'],
                'category_confidence': prediction['confidence'],
                'categorization_method': prediction['method']
            })
            
            categorized.append(enhanced_transaction)
        
        return categorized

    def save_model(self, filepath: str) -> bool:
        """Save trained model to file"""
        if not self.is_trained:
            return False
        
        try:
            model_data = {
                'pipeline': self.model_pipeline,
                'label_encoder': self.label_encoder,
                'is_trained': self.is_trained
            }
            joblib.dump(model_data, filepath)
            return True
        except Exception as e:
            print(f"Error saving model: {e}")
            return False

    def load_model(self, filepath: str) -> bool:
        """Load trained model from file"""
        if not os.path.exists(filepath):
            return False
        
        try:
            model_data = joblib.load(filepath)
            self.model_pipeline = model_data['pipeline']
            self.label_encoder = model_data['label_encoder']
            self.is_trained = model_data['is_trained']
            return True
        except Exception as e:
            print(f"Error loading model: {e}")
            return False

    def get_model_info(self) -> Dict:
        """Get information about the current model"""
        return {
            'is_trained': self.is_trained,
            'has_ml_model': self.model_pipeline is not None,
            'categories': list(self.label_encoder.classes_) if self.label_encoder else list(self.default_categories.keys()),
            'rule_based_categories': list(self.default_categories.keys())
        }