import pandas as pd

# Data preparation
data = [
    ["AMD", 248.57, 289, 300, 150, 880, 1456, 249, 4039],
    ["SXR8 (ETF)", 631, "N/A", 7500, 6000, 15000, 8000, 5000, "15000+"],
    ["GOOGL", 343, 345, 387, 265, 650, 440, 300, 1000],
    ["ASTS", 109, 82, 60, 40, 150, 100, 60, 300],
    ["ZETA", 19, 30, 35, 20, 50, 62, 40, 86],
    ["AMZN", 245, 296, 250, 77, 431, 795, 200, 1000],
    ["SOFI", 22, 27, 30, 15, 65, 150, 45, 300],
    ["OSCR", 14, 16, 20, 11, 30, 40, 18, 80],
    ["ADUR", 13, 33, 40, 20, 60, 100, 50, 144],
    ["HIMS", 27, 42, 72, 20, 120, 142, 26, 200],
    ["NVO", 58, 59, 250, 42, 861, 513, 210, 736],
    ["UBER", 80, 110, 139, 93, 240, 180, 120, 350],
    ["PYPL", 53, 70, 150, 45, 280, 280, 180, 420],
    ["AGI", 3.60, 52, 35, 26, 80, 79, 50, 130],
    ["ABCL", 3.55, 10, 10, 7, 16, 30, 22, 39],
    ["NKE", 62, 76, 100, 35, 170, 121, 73, 148],
    ["PGY", 19, 39, 40, 27, 54, 62, 45, 94],
    ["ZVRA", 9, 23, 15, 10, 24, 30, 20, 40],
    ["TE", 9, 11, 25, 7, 30, 50, 15, 80],
    ["KRKNF", 6, 2, 5, 2, 8, 8, 4, 18],
    ["ONDS", 10, 18, 33, 10, 52, 80, 30, 142]
]

columns = [
    "Ticker", "Current Price (Feb 2026)", "Fair Value (Analyst Target)",
    "2031 Base Case", "2031 Bear Case", "2031 Bull Case",
    "2036 Base Case", "2036 Bear Case", "2036 Bull Case"
]

df = pd.DataFrame(data, columns=columns)

# Notes data
notes_text = """Key Notes:
- Fair Value: Based on current analyst consensus (1-year targets), representing perceived intrinsic value today.
- Projections: Aggregated from sources like 24/7 Wall St, CoinCodex, and Seeking Alpha.
- Base Case: Assumes industry-average growth (8-12%).
- Bear Case: Assumes slowdowns (0-5%, e.g., competition).
- Bull Case: Assumes outperformance (15-25%, e.g., innovation).
- Risks: Projections are estimates; actual results depend on execution, market conditions, and competition.
- SXR8 Note: Projections likely track S&P 500 index values or adjusted returns rather than raw ETF price in some sources.
- Overall Outlook: Many holdings have strong bull cases in tech/healthcare, but diversification reduces risk."""

df_notes = pd.DataFrame([x.split(": ", 1) for x in notes_text.split("\n") if ": " in x], columns=["Category", "Detail"])

# Create Excel writer
file_path = "Portfolio_Analysis_Projections.xlsx"
with pd.ExcelWriter(file_path, engine='xlsxwriter') as writer:
    # Write Main Data
    df.to_excel(writer, sheet_name='Portfolio Data', index=False)
    
    # Write Notes
    df_notes.to_excel(writer, sheet_name='Key Notes', index=False)
    
    # Formatting
    workbook = writer.book
    worksheet = writer.sheets['Portfolio Data']
    notes_sheet = writer.sheets['Key Notes']
    
    # Formats
    header_fmt = workbook.add_format({'bold': True, 'bg_color': '#DCE6F1', 'border': 1})
    currency_fmt = workbook.add_format({'num_format': '$#,##0.00'})
    
    # Apply formatting to Data Sheet
    worksheet.set_column('A:A', 10) # Ticker
    worksheet.set_column('B:I', 15) # Prices
    
    # Apply header format
    for col_num, value in enumerate(df.columns.values):
        worksheet.write(0, col_num, value, header_fmt)
        
    # Apply formatting to Notes Sheet
    notes_sheet.set_column('A:A', 20)
    notes_sheet.set_column('B:B', 100)
    for col_num, value in enumerate(df_notes.columns.values):
        notes_sheet.write(0, col_num, value, header_fmt)

file_path