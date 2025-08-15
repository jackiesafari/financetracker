from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.units import inch

def create_sample_bank_statement():
    filename = "sample_bank_statement.pdf"
    doc = SimpleDocTemplate(filename, pagesize=letter)
    
    # Sample transaction data
    transactions = [
        ["Date", "Description", "Amount"],
        ["01/15/2025", "STARBUCKS COFFEE #2847", "-$4.85"],
        ["01/15/2025", "SALARY DEPOSIT ACME CORP", "$2,500.00"],
        ["01/14/2025", "UBER TRIP 123ABC", "-$15.50"],
        ["01/14/2025", "AMAZON.COM ORDER 456DEF", "-$89.99"],
        ["01/13/2025", "SHELL GAS STATION", "-$45.20"],
        ["01/13/2025", "NETFLIX MONTHLY", "-$15.99"],
        ["01/12/2025", "GROCERY STORE WEGMANS", "-$127.43"],
        ["01/12/2025", "ATM WITHDRAWAL", "-$60.00"],
        ["01/11/2025", "RESTAURANT OLIVE GARDEN", "-$42.67"],
        ["01/11/2025", "ELECTRIC BILL PAYMENT", "-$89.34"],
        ["01/10/2025", "PHARMACY CVS", "-$12.99"],
        ["01/10/2025", "MOVIE THEATER AMC", "-$28.50"],
        ["01/09/2025", "TARGET STORE #1234", "-$67.89"],
        ["01/09/2025", "SPOTIFY PREMIUM", "-$9.99"],
        ["01/08/2025", "COSTCO GASOLINE", "-$52.34"],
        ["01/08/2025", "PIZZA HUT DELIVERY", "-$23.45"],
        ["01/07/2025", "DENTIST OFFICE DR SMITH", "-$150.00"],
        ["01/07/2025", "FREELANCE PAYMENT CLIENT XYZ", "$450.00"],
        ["01/06/2025", "LYFT RIDE 789GHI", "-$22.75"],
        ["01/06/2025", "WHOLE FOODS MARKET", "-$98.76"],
    ]
    
    # Create the story (content)
    story = []
    styles = getSampleStyleSheet()
    
    # Bank header
    title = Paragraph("SAMPLE NATIONAL BANK", styles['Title'])
    story.append(title)
    story.append(Spacer(1, 12))
    
    # Account info
    account_info = Paragraph("Account Statement<br/>Account: ****1234<br/>Period: January 1-15, 2025", styles['Normal'])
    story.append(account_info)
    story.append(Spacer(1, 24))
    
    # Transaction table
    table = Table(transactions)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(table)
    story.append(Spacer(1, 24))
    
    # Summary
    summary = Paragraph("Account Summary<br/>Beginning Balance: $1,234.56<br/>Ending Balance: $3,456.78", styles['Normal'])
    story.append(summary)
    
    # Build PDF
    doc.build(story)
    print(f"Created {filename}")

if __name__ == "__main__":
    create_sample_bank_statement()