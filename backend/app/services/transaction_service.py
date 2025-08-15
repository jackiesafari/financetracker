from pymongo import MongoClient
from typing import List, Optional, Dict, Any
from datetime import datetime
import pandas as pd
import csv
import io
from bson import ObjectId
from app.models.transaction import Transaction, TransactionCreate, TransactionUpdate, TransactionResponse

class TransactionService:
    def __init__(self, mongodb_client: MongoClient):
        self.mongodb_client = mongodb_client
        self.db = mongodb_client.finance_tracker
        self.transactions_collection = self.db.transactions

    async def process_uploaded_file(self, content: bytes, filename: str, user_id: str) -> List[TransactionResponse]:
        """Process uploaded bank statement file"""
        file_extension = filename.split('.')[-1].lower()
        
        if file_extension == 'csv':
            return await self._process_csv(content, user_id)
        elif file_extension == 'pdf':
            return await self._process_pdf(content, user_id)
        else:
            raise ValueError(f"Unsupported file type: {file_extension}")

    async def _process_csv(self, content: bytes, user_id: str) -> List[TransactionResponse]:
        """Process CSV bank statement"""
        try:
            # Decode content and read CSV
            csv_content = content.decode('utf-8')
            csv_reader = csv.DictReader(io.StringIO(csv_content))
            
            transactions = []
            for row in csv_reader:
                # Map CSV columns to our transaction model
                # This is a generic mapping - you'll need to adapt for different banks
                transaction_data = self._map_csv_row_to_transaction(row, user_id)
                if transaction_data:
                    transaction = await self.create_transaction(transaction_data)
                    transactions.append(transaction)
            
            return transactions
            
        except Exception as e:
            raise ValueError(f"Error processing CSV: {str(e)}")

    def _map_csv_row_to_transaction(self, row: Dict[str, str], user_id: str) -> Optional[TransactionCreate]:
        """Map CSV row to transaction model"""
        try:
            # Get date
            date_str = row.get('Date')
            if not date_str:
                return None
            
            # Parse date
            try:
                transaction_date = pd.to_datetime(date_str).to_pydatetime()
            except:
                return None
            
            # Get amount
            amount_str = row.get('Amount')
            if not amount_str:
                return None
            
            try:
                amount_val = float(amount_str.replace('$', '').replace(',', ''))
                amount = abs(amount_val)  # Store as positive number
                
                # Determine transaction type from Type column or amount sign
                type_str = row.get('Type', '').lower()
                if type_str == 'income' or amount_val > 0:
                    transaction_type = "income"
                else:
                    transaction_type = "expense"
                    
            except ValueError:
                return None
            
            # Get description
            description = row.get('Description', 'Unknown transaction')
            
            return TransactionCreate(
                user_id=user_id,  # Now properly passed from auth
                date=transaction_date,
                amount=amount,
                description=description,
                transaction_type=transaction_type,
                merchant=row.get('Merchant', 'Unknown'),  # Provide default merchant
                original_data=row
            )
            
        except Exception as e:
            print(f"Error mapping CSV row: {e}")
            return None

    async def _process_pdf(self, content: bytes, user_id: str) -> List[TransactionResponse]:
        """Process PDF bank statement"""
        # TODO: Implement PDF parsing
        # This would use PyPDF2 or similar to extract text and parse transactions
        raise NotImplementedError("PDF processing not yet implemented")

    async def create_transaction(self, transaction_data: TransactionCreate) -> dict:
        """Create new transaction in MongoDB"""
        transaction_dict = transaction_data.dict()
        transaction_dict['created_at'] = datetime.utcnow()
        transaction_dict['updated_at'] = datetime.utcnow()
        
        result = self.transactions_collection.insert_one(transaction_dict)
        transaction_dict['_id'] = result.inserted_id
        transaction_dict['id'] = str(result.inserted_id)
        
        # Convert ObjectId to string for serialization
        transaction_dict['_id'] = str(transaction_dict['_id'])
        
        return transaction_dict

    async def get_transactions(
        self,
        user_id: str,
        limit: int = 100,
        skip: int = 0,
        category: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> List[TransactionResponse]:
        """Get transactions with filtering"""
        
        # Build query filter
        query_filter = {"user_id": user_id}
        
        if category:
            query_filter["category"] = category
        
        if start_date or end_date:
            date_filter = {}
            if start_date:
                date_filter["$gte"] = start_date
            if end_date:
                date_filter["$lte"] = end_date
            query_filter["date"] = date_filter
        
        # Execute query
        cursor = self.transactions_collection.find(query_filter)\
            .sort("date", -1)\
            .skip(skip)\
            .limit(limit)
        
        transactions = []
        for doc in cursor:
            doc['id'] = str(doc['_id'])
            doc['_id'] = str(doc['_id'])  # Convert ObjectId to string
            transactions.append(doc)  # Return dict instead of TransactionResponse
        
        return transactions

    async def get_transaction_by_id(self, transaction_id: str) -> Optional[dict]:
        """Get transaction by ID"""
        try:
            doc = self.transactions_collection.find_one({"_id": ObjectId(transaction_id)})
            if doc:
                doc['id'] = str(doc['_id'])
                doc['_id'] = str(doc['_id'])  # Convert ObjectId to string
                return doc
            return None
        except:
            return None

    async def update_transaction(self, transaction_id: str, update_data: TransactionUpdate) -> Optional[TransactionResponse]:
        """Update transaction"""
        try:
            update_dict = update_data.dict(exclude_unset=True)
            update_dict['updated_at'] = datetime.utcnow()
            
            result = self.transactions_collection.update_one(
                {"_id": ObjectId(transaction_id)},
                {"$set": update_dict}
            )
            
            if result.modified_count > 0:
                return await self.get_transaction_by_id(transaction_id)
            return None
        except:
            return None

    async def delete_transaction(self, transaction_id: str) -> bool:
        """Delete transaction"""
        try:
            result = self.transactions_collection.delete_one({"_id": ObjectId(transaction_id)})
            return result.deleted_count > 0
        except:
            return False