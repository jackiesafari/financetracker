import pdfplumber
import pandas as pd
import re
from typing import List, Dict, Optional
from datetime import datetime

class PDFBankStatementParser:
    def __init__(self):
        self.common_date_patterns = [
            r'\d{1,2}/\d{1,2}/\d{4}',
            r'\d{1,2}-\d{1,2}-\d{4}',
            r'\d{4}-\d{1,2}-\d{1,2}',
            r'\w{3}\s+\d{1,2},?\s+\d{4}'
        ]
        self.amount_pattern = r'-?\$?[\d,]+\.?\d*'

    def parse_pdf_statement(self, pdf_path: str) -> List[Dict]:
        """Parse a PDF bank statement and extract transactions"""
        transactions = []
        
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    page_transactions = self._extract_transactions_from_text(text)
                    transactions.extend(page_transactions)
                
                # Also try to extract tables
                tables = page.extract_tables()
                for table in tables:
                    if table:
                        table_transactions = self._extract_transactions_from_table(table)
                        transactions.extend(table_transactions)
        
        return self._clean_and_deduplicate_transactions(transactions)

    def _extract_transactions_from_text(self, text: str) -> List[Dict]:
        """Extract transactions from raw text"""
        transactions = []
        lines = text.split('\n')
        
        for line in lines:
            transaction = self._parse_transaction_line(line)
            if transaction:
                transactions.append(transaction)
        
        return transactions

    def _extract_transactions_from_table(self, table: List[List]) -> List[Dict]:
        """Extract transactions from table format"""
        transactions = []
        
        # Skip header row
        for row in table[1:] if len(table) > 1 else []:
            if row and len(row) >= 3:
                transaction = self._parse_table_row(row)
                if transaction:
                    transactions.append(transaction)
        
        return transactions

    def _parse_transaction_line(self, line: str) -> Optional[Dict]:
        """Parse a single line of text for transaction data"""
        line = line.strip()
        if not line or len(line) < 10:
            return None
        
        # Find date
        date_match = None
        for pattern in self.common_date_patterns:
            date_match = re.search(pattern, line)
            if date_match:
                break
        
        if not date_match:
            return None
        
        date_str = date_match.group()
        
        # Find amount (typically at the end)
        amount_matches = re.findall(self.amount_pattern, line)
        if not amount_matches:
            return None
        
        amount_str = amount_matches[-1]  # Take the last amount found
        
        # Extract description (everything between date and amount)
        date_end = date_match.end()
        amount_start = line.rfind(amount_str)
        description = line[date_end:amount_start].strip()
        
        return {
            'date': self._parse_date(date_str),
            'description': description,
            'amount': self._parse_amount(amount_str),
            'raw_line': line
        }

    def _parse_table_row(self, row: List) -> Optional[Dict]:
        """Parse a table row for transaction data"""
        if not row or len(row) < 3:
            return None
        
        # Common table formats: [Date, Description, Amount] or [Date, Description, Debit, Credit]
        date_str = str(row[0]).strip() if row[0] else ""
        description = str(row[1]).strip() if row[1] else ""
        
        # Try to find amount in remaining columns
        amount = None
        for col in row[2:]:
            if col:
                col_str = str(col).strip()
                if re.match(self.amount_pattern, col_str):
                    amount = self._parse_amount(col_str)
                    break
        
        if not amount or not date_str:
            return None
        
        return {
            'date': self._parse_date(date_str),
            'description': description,
            'amount': amount,
            'raw_row': row
        }

    def _parse_date(self, date_str: str) -> Optional[str]:
        """Parse date string to standardized format"""
        try:
            # Try different date formats
            for fmt in ['%m/%d/%Y', '%m-%d-%Y', '%Y-%m-%d', '%b %d, %Y', '%B %d %Y']:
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
        try:
            # Remove currency symbols and commas
            clean_amount = re.sub(r'[^\d.-]', '', amount_str)
            return float(clean_amount)
        except:
            return None

    def _clean_and_deduplicate_transactions(self, transactions: List[Dict]) -> List[Dict]:
        """Clean and remove duplicate transactions"""
        clean_transactions = []
        seen = set()
        
        for transaction in transactions:
            if transaction['date'] and transaction['amount'] is not None:
                # Create a unique key for deduplication
                key = (transaction['date'], transaction['description'], transaction['amount'])
                if key not in seen:
                    seen.add(key)
                    clean_transactions.append(transaction)
        
        return sorted(clean_transactions, key=lambda x: x['date'])