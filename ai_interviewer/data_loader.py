import pandas as pd
import os
from typing import List, Dict, Any, Optional

class ExcelDataLoader:
    """
    Loads and manages Excel interview questions dataset
    Handles your 300-question dataset with proper categorization
    """
    
    def __init__(self, excel_path: str = "data/Excel_Interview_Questions_Dataset.xlsx"):
        self.excel_path = excel_path
        self.questions_df = None
        self.load_dataset()
    
    def load_dataset(self):
        """Load questions from your Excel dataset"""
        try:
            if os.path.exists(self.excel_path):
                # Try to load your Excel file
                self.questions_df = pd.read_excel(self.excel_path)
                print(f"✅ Loaded {len(self.questions_df)} questions from {self.excel_path}")
                
                # Standardize column names (adjust based on your Excel structure)
                column_mapping = {
                    'Question': 'question',
                    'Expected Answer': 'expectedAnswer', 
                    'Level': 'level',
                    'Category': 'category',
                    'Keywords': 'keywords',
                    'Hint': 'hint'
                }
                
                # Rename columns to standardize
                for old_col, new_col in column_mapping.items():
                    if old_col in self.questions_df.columns:
                        self.questions_df = self.questions_df.rename(columns={old_col: new_col})
                
            else:
                print(f"⚠️ Excel file not found at {self.excel_path}")
                print("Please make sure your Excel file is in the correct location")
                self.questions_df = pd.DataFrame()  # Empty dataframe
                
        except Exception as e:
            print(f"❌ Error loading Excel dataset: {e}")
            self.questions_df = pd.DataFrame()
    
    def get_questions_by_level(self, level: str) -> List[Dict[str, Any]]:
        """
        Get questions filtered by skill level
        
        Args:
            level: 'Basic', 'Intermediate', or 'Advanced'
            
        Returns:
            List of question dictionaries
        """
        if self.questions_df is None or self.questions_df.empty:
            return []
        
        try:
            # Filter by level (case insensitive)
            filtered_df = self.questions_df[
                self.questions_df['level'].str.lower() == level.lower()
            ]
            
            # Convert to list of dictionaries
            questions = filtered_df.to_dict('records')
            
            print(f"📊 Found {len(questions)} questions for {level} level")
            return questions
            
        except Exception as e:
            print(f"Error filtering questions by level: {e}")
            return []
    
    def get_questions_by_category(self, category: str, level: str = None) -> List[Dict[str, Any]]:
        """
        Get questions by category and optionally by level
        
        Args:
            category: Question category (e.g., 'Formulas', 'Shortcuts')
            level: Optional skill level filter
            
        Returns:
            List of question dictionaries
        """
        if self.questions_df is None or self.questions_df.empty:
            return []
        
        try:
            # Start with category filter
            filtered_df = self.questions_df[
                self.questions_df['category'].str.lower() == category.lower()
            ]
            
            # Add level filter if specified
            if level:
                filtered_df = filtered_df[
                    filtered_df['level'].str.lower() == level.lower()
                ]
            
            return filtered_df.to_dict('records')
            
        except Exception as e:
            print(f"Error filtering questions by category: {e}")
            return []
    
    def get_random_questions(self, level: str, count: int = 10) -> List[Dict[str, Any]]:
        """
        Get random questions for specified level
        
        Args:
            level: Skill level
            count: Number of questions to return
            
        Returns:
            List of random question dictionaries
        """
        all_questions = self.get_questions_by_level(level)
        
        if len(all_questions) <= count:
            return all_questions
        
        import random
        return random.sample(all_questions, count)
    
    def get_dataset_stats(self) -> Dict[str, Any]:
        """Get statistics about the loaded dataset"""
        if self.questions_df is None or self.questions_df.empty:
            return {'error': 'No dataset loaded'}
        
        try:
            stats = {
                'total_questions': len(self.questions_df),
                'questions_by_level': self.questions_df['level'].value_counts().to_dict(),
                'questions_by_category': self.questions_df['category'].value_counts().to_dict(),
                'unique_categories': list(self.questions_df['category'].unique()),
                'unique_levels': list(self.questions_df['level'].unique())
            }
            
            return stats
            
        except Exception as e:
            return {'error': f'Error generating stats: {e}'}
    
    def validate_dataset(self) -> Dict[str, Any]:
        """Validate that the dataset has required columns and data"""
        if self.questions_df is None or self.questions_df.empty:
            return {'valid': False, 'errors': ['No dataset loaded']}
        
        required_columns = ['question', 'level']
        optional_columns = ['expectedAnswer', 'category', 'keywords', 'hint']
        
        errors = []
        warnings = []
        
        # Check required columns
        for col in required_columns:
            if col not in self.questions_df.columns:
                errors.append(f"Missing required column: {col}")
        
        # Check optional columns
        for col in optional_columns:
            if col not in self.questions_df.columns:
                warnings.append(f"Missing optional column: {col}")
        
        # Check data quality
        if 'question' in self.questions_df.columns:
            empty_questions = self.questions_df['question'].isna().sum()
            if empty_questions > 0:
                warnings.append(f"{empty_questions} questions have missing text")
        
        return {
            'valid': len(errors) == 0,
            'errors': errors,
            'warnings': warnings,
            'total_records': len(self.questions_df),
            'columns_found': list(self.questions_df.columns)
        }