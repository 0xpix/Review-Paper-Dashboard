import pandas as pd
from typing import List, Dict

class MLCategoryProcessor:
    """
    A comprehensive processor for handling ML Algorithm Categories with multiple values.
    Provides various methods to clean, split, and standardize ML category data.
    """

    def __init__(self, data: pd.DataFrame, category_column: str = 'ML Algorithm Category'):
        """
        Initialize the processor with data and category column name.

        Args:
            data (pd.DataFrame): The dataset containing ML categories
            category_column (str): Name of the column containing ML categories
        """
        self.data = data.copy()
        self.category_column = category_column
        self.original_data = data.copy()

    def standardize_categories(self) -> pd.DataFrame:
        """
        Standardize category names to ensure consistency.

        Returns:
            pd.DataFrame: Data with standardized category names
        """
        data = self.data.copy()

        # Define standardization mapping
        standardization_map = {
            'deep learning': 'Deep Learning',
            'traditional ml': 'Traditional ML',
            'machine learning': 'Traditional ML',
            'classical ml': 'Traditional ML',
            'conventional ml': 'Traditional ML',
            'neural networks': 'Deep Learning',
            'neural network': 'Deep Learning',
            'cnn': 'Deep Learning',
            'rnn': 'Deep Learning',
            'lstm': 'Deep Learning'
        }

        def standardize_single_category(category):
            if pd.isna(category):
                return category

            # Convert to string and lowercase for comparison
            category_str = str(category).strip()
            category_lower = category_str.lower()

            # Check if it's in our standardization map
            if category_lower in standardization_map:
                return standardization_map[category_lower]

            # If not found, return the original with proper capitalization
            return category_str

        # Apply standardization to each category (handling comma-separated values)
        def standardize_multi_categories(categories):
            if pd.isna(categories):
                return categories

            category_list = [cat.strip() for cat in str(categories).split(',')]
            standardized_list = [standardize_single_category(cat) for cat in category_list]
            return ', '.join(standardized_list)

        data[self.category_column] = data[self.category_column].apply(standardize_multi_categories)
        return data

    def split_into_separate_rows(self, standardize: bool = True) -> pd.DataFrame:
        """
        Split rows with multiple ML categories into separate rows.

        Args:
            standardize (bool): Whether to standardize category names first

        Returns:
            pd.DataFrame: Data with each ML category in a separate row
        """
        data = self.standardize_categories() if standardize else self.data.copy()

        exploded_rows = []

        for idx, row in data.iterrows():
            ml_category = row[self.category_column]

            try:
                is_null = pd.isna(ml_category) or str(ml_category).strip() == ''  # type: ignore
            except:
                is_null = ml_category is None or str(ml_category).strip() == ''

            if is_null:  # type: ignore
                # Keep rows with NaN categories
                exploded_rows.append(row)
            else:
                # Split by comma and create separate rows
                categories = [cat.strip() for cat in str(ml_category).split(',')]
                categories = [cat for cat in categories if cat]  # Remove empty strings

                for category in categories:
                    new_row = row.copy()
                    new_row[self.category_column] = category
                    exploded_rows.append(new_row)

        result_df = pd.DataFrame(exploded_rows)
        result_df.reset_index(drop=True, inplace=True)
        return result_df

    def create_binary_columns(self, standardize: bool = True) -> pd.DataFrame:
        """
        Create binary columns for each ML category (one-hot encoding approach).

        Args:
            standardize (bool): Whether to standardize category names first

        Returns:
            pd.DataFrame: Data with binary columns for each ML category
        """
        data = self.standardize_categories() if standardize else self.data.copy()

        # Get all unique categories
        all_categories = set()
        for categories in data[self.category_column].dropna():
            category_list = [cat.strip() for cat in str(categories).split(',')]
            all_categories.update(category_list)

        all_categories = sorted(list(all_categories))

        # Create binary columns
        for category in all_categories:
            column_name = f"uses_{category.replace(' ', '_').replace(',', '').lower()}"
            data[column_name] = data[self.category_column].apply(
                lambda x: 1 if pd.notna(x) and category in str(x) else 0
            )

        return data

    def get_primary_category(self, priority_order: List[str] | None = None, standardize: bool = True) -> pd.DataFrame:
        """
        Extract the primary category based on a priority order.

        Args:
            priority_order (List[str]): Order of priority for categories.
                                      Defaults to ['Deep Learning', 'Traditional ML']
            standardize (bool): Whether to standardize category names first

        Returns:
            pd.DataFrame: Data with primary category only
        """
        if priority_order is None:
            priority_order = ['Deep Learning', 'Traditional ML']

        data = self.standardize_categories() if standardize else self.data.copy()

        def extract_primary(categories):
            if pd.isna(categories):
                return categories

            category_list = [cat.strip() for cat in str(categories).split(',')]

            # Return first category that matches priority order
            for priority_cat in priority_order:
                if priority_cat in category_list:
                    return priority_cat

            # If no priority match, return first category
            return category_list[0] if category_list else None

        data[f'{self.category_column}_Primary'] = data[self.category_column].apply(extract_primary)
        return data

    def create_combined_category(self, standardize: bool = True) -> pd.DataFrame:
        """
        Create a new combined category for multi-category rows.

        Args:
            standardize (bool): Whether to standardize category names first

        Returns:
            pd.DataFrame: Data with combined categories
        """
        data = self.standardize_categories() if standardize else self.data.copy()

        def combine_categories(categories):
            if pd.isna(categories):
                return categories

            category_list = [cat.strip() for cat in str(categories).split(',')]
            category_list = sorted(list(set(category_list)))  # Remove duplicates and sort

            if len(category_list) == 1:
                return category_list[0]
            elif len(category_list) > 1:
                return 'Hybrid (' + ', '.join(category_list) + ')'
            else:
                return None

        data[f'{self.category_column}_Combined'] = data[self.category_column].apply(combine_categories)
        return data

    def get_category_statistics(self) -> Dict:
        """
        Get statistics about ML categories in the dataset.

        Returns:
            Dict: Statistics including counts, percentages, and multi-category info
        """
        stats = {}

        # Basic counts
        total_rows = len(self.data)
        non_null_categories = self.data[self.category_column].notna().sum()

        # Multi-category detection
        multi_category_mask = self.data[self.category_column].str.contains(',', na=False)
        multi_category_count = int(multi_category_mask.sum())

        # Category frequency (after splitting)
        split_data = self.split_into_separate_rows()
        category_counts = split_data[self.category_column].value_counts()

        stats = {
            'total_rows': total_rows,
            'rows_with_categories': non_null_categories,
            'rows_with_multiple_categories': multi_category_count,
            'percentage_multi_category': (multi_category_count / non_null_categories * 100) if non_null_categories > 0 else 0,
            'unique_categories': category_counts.to_dict(),
            'most_common_category': category_counts.index[0] if len(category_counts) > 0 else None,
            'category_distribution': category_counts
        }

        return stats

    def clean_categories(self, remove_duplicates: bool = True, standardize: bool = True) -> pd.DataFrame:
        """
        Clean the category data by removing duplicates and standardizing names.

        Args:
            remove_duplicates (bool): Whether to remove duplicate categories in the same row
            standardize (bool): Whether to standardize category names

        Returns:
            pd.DataFrame: Cleaned data
        """
        data = self.standardize_categories() if standardize else self.data.copy()

        def clean_single_row(categories):
            if pd.isna(categories):
                return categories

            category_list = [cat.strip() for cat in str(categories).split(',')]
            category_list = [cat for cat in category_list if cat]  # Remove empty strings

            if remove_duplicates:
                # Remove duplicates while preserving order
                seen = set()
                category_list = [cat for cat in category_list if not (cat in seen or seen.add(cat))]

            return ', '.join(category_list) if category_list else None

        data[self.category_column] = data[self.category_column].apply(clean_single_row)
        return data


# Convenience functions for direct use
def process_ml_categories(data: pd.DataFrame,
                         method: str = 'split',
                         category_column: str = 'ML Algorithm Category',
                         **kwargs) -> pd.DataFrame:
    """
    Process ML categories using the specified method.

    Args:
        data (pd.DataFrame): Input data
        method (str): Processing method - 'split', 'binary', 'primary', 'combined', 'clean'
        category_column (str): Name of the ML category column
        **kwargs: Additional arguments for specific methods

    Returns:
        pd.DataFrame: Processed data
    """
    processor = MLCategoryProcessor(data, category_column)

    if method == 'split':
        return processor.split_into_separate_rows(**kwargs)
    elif method == 'binary':
        return processor.create_binary_columns(**kwargs)
    elif method == 'primary':
        return processor.get_primary_category(**kwargs)
    elif method == 'combined':
        return processor.create_combined_category(**kwargs)
    elif method == 'clean':
        return processor.clean_categories(**kwargs)
    else:
        raise ValueError(f"Unknown method: {method}. Available methods: 'split', 'binary', 'primary', 'combined', 'clean'")


def get_ml_category_stats(data: pd.DataFrame, category_column: str = 'ML Algorithm Category') -> Dict:
    """
    Get statistics about ML categories in the dataset.

    Args:
        data (pd.DataFrame): Input data
        category_column (str): Name of the ML category column

    Returns:
        Dict: Statistics about the ML categories
    """
    processor = MLCategoryProcessor(data, category_column)
    return processor.get_category_statistics()
