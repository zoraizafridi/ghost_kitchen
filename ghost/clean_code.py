import os
import glob
import tokenize
import io
import emoji
import re

def clean_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        source_code = f.read()

    
    io_obj = io.StringIO(source_code)
    out = ""
    prev_toktype = tokenize.INDENT
    last_lineno = -1
    last_col = 0
    
    try:
        for tok in tokenize.generate_tokens(io_obj.readline):
            token_type = tok[0]
            token_string = tok[1]
            start_line, start_col = tok[2]
            end_line, end_col = tok[3]
            
            if start_line > last_lineno:
                last_col = 0
            if start_col > last_col:
                out += (""* (start_col - last_col))
                
            if token_type == tokenize.COMMENT:
                pass 
            else:
                out += token_string
                
            last_col = end_col
            last_lineno = end_line
    except tokenize.TokenError:
        
        print(f"Token error in {filepath}")
        out = source_code

    
    out = emoji.replace_emoji(out, replace="")
    
    
    symbols = ["", "", "", "", "", ""]
    for sym in symbols:
        out = out.replace(sym, "")
        
    
    
    
    out = out.replace('"', '"').replace('"', '"').replace('" ', '"').replace("'", "'").replace("'", "'").replace("' ", "'")
    
    
    out = out.replace('("', '("').replace("('", "('")
    
    
    
    out = re.sub(r'(["\'])\s+', r'\1', out)
    out = re.sub(r'\s+(["\'])', r'\1', out)

    
    
    
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(out)


def safe_clean_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        source_code = f.read()

    
    io_obj = io.StringIO(source_code)
    out = ""
    last_lineno = -1
    last_col = 0
    
    try:
        for tok in tokenize.generate_tokens(io_obj.readline):
            token_type = tok[0]
            token_string = tok[1]
            start_line, start_col = tok[2]
            end_line, end_col = tok[3]
            
            if start_line > last_lineno:
                last_col = 0
            if start_col > last_col:
                out += (""* (start_col - last_col))
                
            if token_type == tokenize.COMMENT:
                pass 
            else:
                out += token_string
                
            last_col = end_col
            last_lineno = end_line
    except tokenize.TokenError:
        print(f"Token error in {filepath}")
        out = source_code

    
    out = emoji.replace_emoji(out, replace="")
    
    
    symbols = ["", "", "", "", "", ""]
    for sym in symbols:
        out = out.replace(sym + " ", "")
        out = out.replace(sym + "", "")
        out = out.replace(""+ sym, "")
        out = out.replace(sym, "")
        
    
    
    
    out = out.replace('("', '("').replace("('", "('")
    out = out.replace('"', '"').replace("'", "'") 
    
    
    
    
    
    
    
    
    
    out = out.replace('"Refresh Metrics"', '"Refresh Metrics"')
    out = out.replace('"Filters"', '"Filters"')
    out = out.replace('"All Items"', '"All Items"')
    out = out.replace('"No active', '"No active')
    out = out.replace('"Super Admin', '"Super Admin')
    out = out.replace('"Failed to', '"Failed to')
    out = out.replace('"Branches"', '"Branches"')
    out = out.replace('"Brands & Kitchens"', '"Brands & Kitchens"')
    out = out.replace('"Add Branch"', '"Add Branch"')
    out = out.replace('"Schedules"', '"Schedules"')
    out = out.replace('"Staff List"', '"Staff List"')
    out = out.replace('"Hire Staff Member"', '"Hire Staff Member"')
    out = out.replace('"Fire Staff Member"', '"Fire Staff Member"')
    out = out.replace('"Alerts"', '"Alerts"')
    out = out.replace('"Stock Levels"', '"Stock Levels"')
    out = out.replace('"Suggestions"', '"Suggestions"')
    out = out.replace('"Purchase Orders"', '"Purchase Orders"')
    out = out.replace('"Transactions"', '"Transactions"')
    out = out.replace('"View Orders"', '"View Orders"')
    out = out.replace('"Create Purchase"', '"Create Purchase"')
    out = out.replace('"Supplier Pricing"', '"Supplier Pricing"')
    out = out.replace('"Back to Main Menu"', '"Back to Main Menu"')
    out = out.replace('"Sign In "', '"Sign In "')
    out = out.replace('"Yes"', '"Yes"')
    out = out.replace('"No"', '"No"')
    out = out.replace('("', '("')
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(out)

for py_file in glob.glob("**/*.py", recursive=True):
    if "venv"not in py_file and "site-packages"not in py_file and "scratch"not in py_file:
        print(f"Cleaning {py_file}...")
        safe_clean_file(py_file)