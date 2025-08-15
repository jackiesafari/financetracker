from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from typing import List
import tempfile
import os
from app.utils.pdf_parser import PDFBankStatementParser
from app.utils.csv_parser import CSVBankStatementParser

router = APIRouter()

@router.post("/upload")
async def upload_bank_statement(file: UploadFile = File(...)):
    """Upload and parse bank statement (CSV or PDF)"""
    
    # Validate file type
    allowed_extensions = {'.csv', '.pdf'}
    file_extension = os.path.splitext(file.filename)[1].lower()
    
    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"File type {file_extension} not supported. Allowed types: {', '.join(allowed_extensions)}"
        )
    
    # Create temporary file
    with tempfile.NamedTemporaryFile(delete=False, suffix=file_extension) as temp_file:
        content = await file.read()
        temp_file.write(content)
        temp_file_path = temp_file.name
    
    try:
        transactions = []
        
        if file_extension == '.pdf':
            # Parse PDF
            parser = PDFBankStatementParser()
            transactions = parser.parse_pdf_statement(temp_file_path)
            
        elif file_extension == '.csv':
            # Parse CSV
            parser = CSVBankStatementParser()
            transactions = parser.parse_csv_statement(temp_file_path)
        
        # Clean up temp file
        os.unlink(temp_file_path)
        
        return {
            "message": f"Successfully parsed {len(transactions)} transactions",
            "filename": file.filename,
            "file_type": file_extension,
            "transactions_count": len(transactions),
            "transactions": transactions[:10] if len(transactions) > 10 else transactions,  # Return first 10 for preview
            "has_more": len(transactions) > 10
        }
        
    except Exception as e:
        # Clean up temp file on error
        if os.path.exists(temp_file_path):
            os.unlink(temp_file_path)
        
        raise HTTPException(
            status_code=422,
            detail=f"Error parsing file: {str(e)}"
        )

@router.post("/preview")
async def preview_file(file: UploadFile = File(...)):
    """Preview file structure to help with manual column mapping"""
    
    file_extension = os.path.splitext(file.filename)[1].lower()
    
    if file_extension != '.csv':
        raise HTTPException(
            status_code=400,
            detail="Preview is only available for CSV files"
        )
    
    with tempfile.NamedTemporaryFile(delete=False, suffix=file_extension) as temp_file:
        content = await file.read()
        temp_file.write(content)
        temp_file_path = temp_file.name
    
    try:
        parser = CSVBankStatementParser()
        preview_data = parser.get_sample_data(temp_file_path, rows=5)
        
        # Clean up temp file
        os.unlink(temp_file_path)
        
        return {
            "filename": file.filename,
            "preview": preview_data
        }
        
    except Exception as e:
        # Clean up temp file on error
        if os.path.exists(temp_file_path):
            os.unlink(temp_file_path)
        
        raise HTTPException(
            status_code=422,
            detail=f"Error previewing file: {str(e)}"
        )

@router.get("/health")
async def upload_health_check():
    """Health check for upload service"""
    return {"status": "healthy", "service": "upload"}