import pandas as pd
import re
from typing import List, Dict, Optional
from datetime import datetime

class CSVBankStatementParser:
    def __init__(self):
        self.common_date_columns = ['date', 'transaction_date', 'posted_date', 'Date', 'Transaction Date']
        self.common_description_columns = ['description', 'memo', 'payee', 'Description', 'Memo', 'Payee']
        self.common_amount_columns = ['amount', 'Amount', 'transaction_amount', 'Transaction Amount']
        self.debit_columns = ['debit', 'Debit', 'withdrawal', 'Withdrawal']
        self.credit_columns = ['credit', 'Credit', 'deposit', 'Deposit']

    def parse_csv_statement(self, csv_path: str, encoding: str = 'utf-8') -> List[Dict]:
        """Parse a CSV bank statement and extract transactions"""
        try:
            # Try different encodings
            for enc in [encoding, 'utf-8', 'latin-1', 'cp1252']:
                try:
                    df = pd.read_csv(csv_path, encoding=enc)
                    break
                except UnicodeDecodeError:
                    continue
            else:
                raise ValueError("Could not decode CSV file with any common encoding")
            
            # Auto-detect column mappings
            column_mapping = self._detect_column_mapping(df.columns)
            
            if not column_mapping['date'] or not column_mapping['description']:
                raise ValueError("Could not identify required date and description columns")
            
            transactions = []
            
            for _, row in df.iterrows():
                transaction = self._parse_csv_row(row, column_mapping)
                if transaction:
                    transactions.append(transaction)
            
            return sorted(transactions, key=lambda x: x['date'] if x['date'] else '0000-00-00')
            
        except Exception as e:
            raise ValueError(f"Error parsing CSV: {str(e)}")

    def _detect_column_mapping(self, columns: List[str]) -> Dict[str, Optional[str]]:
        """Auto-detect column mappings based on common bank CSV formats"""
        mapping = {
            'date': None,
            'description': None,
            'amount': None,
            'debit': None,
            'credit': None
        }
        
        # Convert to list for case-insensitive comparison
        columns_lower = [col.lower() for col in columns]
        
        # Find date column
        for col in columns:
            if any(date_col.lower() in col.lower() for date_col in self.common_date_columns):
                mapping['date'] = col
                break
        
        # Find description column
        for col in columns:
            if any(desc_col.lower() in col.lower() for desc_col in self.common_description_columns):
                mapping['description'] = col
                break
        
        # Find amount columns
        for col in columns:
            col_lower = col.lower()
            
            # Check for single amount column
            if any(amt_col.lower() in col_lower for amt_col in self.common_amount_columns):
                mapping['amount'] = col
            
            # Check for debit column
            elif any(debit_col.lower() in col_lower for debit_col in self.debit_columns):
                mapping['debit'] = col
            
            # Check for credit column
            elif any(credit_col.lower() in col_lower for credit_col in self.credit_columns):
                mapping['credit'] = col
        
        return mapping

    def _parse_csv_row(self, row: pd.Series, column_mapping: Dict[str, Optional[str]]) -> Optional[Dict]:
        """Parse a single CSV row into transaction format"""
        try:
            # Extract date
            date_str = str(row[column_mapping['date']]).strip() if column_mapping['date'] else ""
            parsed_date = self._parse_date(date_str)
            if not parsed_date:
                return None
            
            # Extract description
            description = str(row[column_mapping['description']]).strip() if column_mapping['description'] else ""
            
            # Extract amount
            amount = None
            
            if column_mapping['amount']:
                # Single amount column
                amount = self._parse_amount(str(row[column_mapping['amount']]))
            elif column_mapping['debit'] and column_mapping['credit']:
                # Separate debit/credit columns
                debit = self._parse_amount(str(row[column_mapping['debit']]))
                credit = self._parse_amount(str(row[column_mapping['credit']]))
                
                if debit and debit != 0:
                    amount = -abs(debit)  # Debits are negative
                elif credit and credit != 0:
                    amount = abs(credit)  # Credits are positive
            
            if amount is None or amount == 0:
                return None
            
            return {
                'date': parsed_date,
                'description': description,
                'amount': amount,
                'raw_row': dict(row)
            }
            
        except Exception:
            return None

    def _parse_date(self, date_str: str) -> Optional[str]:
        """Parse date string to standardized format"""
        if not date_str or date_str.lower() in ['nan', 'none', '']:
            return None
            
        try:
            # Try different date formats
            formats = [
                '%m/%d/%Y', '%m-%d-%Y', '%Y-%m-%d', '%m/%d/%y', '%m-%d-%y',
                '%B %d, %Y', '%b %d, %Y', '%d/%m/%Y', '%d-%m-%Y',
                '%Y/%m/%d', '%d %B %Y', '%d %b %Y'
            ]
            
            for fmt in formats:
                try:
                    date_obj = datetime.strptime(date_str, fmt)
                    return date_obj.strftime('%Y-%m-%d')
                except ValueError:
                    continue
            return None
        except:
            return None

    def _parse_amount(self, amount_str: str) -> Optional[float]:
        """Parse amount string to float"""
        if not amount_str or amount_str.lower() in ['nan', 'none', '']:
            return None
            
        try:
            # Handle parentheses (negative amounts in accounting format)
            if '(' in amount_str and ')' in amount_str:
                amount_str = '-' + amount_str.replace('(', '').replace(')', '')
            
            # Remove currency symbols and commas
            clean_amount = re.sub(r'[^\d.-]', '', amount_str)
            
            if not clean_amount:
                return None
                
            return float(clean_amount)
        except:
            return None

    def get_sample_data(self, csv_path: str, rows: int = 5) -> Dict:
        """Get sample data to help with manual column mapping"""
        try:
            df = pd.read_csv(csv_path, nrows=rows)
            return {
                'columns': list(df.columns),
                'sample_data': df.to_dict('records'),
                'detected_mapping': self._detect_column_mapping(df.columns)
            }
        except Exception as e:
            return {'error': str(e)}