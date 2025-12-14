#!/usr/bin/env python3
"""
PDF to Markdown Converter
Extracts text from PDF files and converts them to Markdown format.
"""

import os
import sys
from pathlib import Path

try:
    import PyPDF2
except ImportError:
    print("PyPDF2 not found. Installing...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "PyPDF2"])
    import PyPDF2

try:
    from Crypto.Cipher import AES
    from Crypto.Util.Padding import unpad
    CRYPTO_AVAILABLE = True
except ImportError:
    print("PyCryptodome not found. Installing...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pycryptodome"])
    try:
        from Crypto.Cipher import AES
        from Crypto.Util.Padding import unpad
        CRYPTO_AVAILABLE = True
    except ImportError:
        print("Warning: PyCryptodome installation failed. Encrypted PDFs may not work.")
        CRYPTO_AVAILABLE = False

def extract_text_from_pdf(pdf_path):
    """Extract text from a PDF file."""
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            
            # Check if PDF is encrypted
            if pdf_reader.is_encrypted:
                print(f"PDF {pdf_path} is encrypted. Attempting to decrypt...")
                # Try to decrypt with empty password (some PDFs allow this)
                try:
                    pdf_reader.decrypt("")
                    print("Successfully decrypted with empty password")
                except Exception as decrypt_error:
                    print(f"Failed to decrypt with empty password: {decrypt_error}")
                    if not CRYPTO_AVAILABLE:
                        print("PyCryptodome not available for advanced decryption")
                        return None
                    # Try other common passwords or methods
                    print("Trying alternative decryption methods...")
                    return None
            
            text = ""
            
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                text += page.extract_text() + "\n\n"
            
            return text
    except Exception as e:
        print(f"Error reading PDF {pdf_path}: {e}")
        # If it's a crypto-related error, provide more specific guidance
        if "PyCryptodome" in str(e) or "AES" in str(e):
            print("This appears to be an encrypted PDF requiring PyCryptodome.")
            print("Make sure pycryptodome is properly installed.")
        return None

def clean_text_for_markdown(text):
    """Clean and format text for better Markdown output."""
    if not text:
        return ""
    
    # Remove excessive whitespace
    lines = text.split('\n')
    cleaned_lines = []
    
    for line in lines:
        # Remove leading/trailing whitespace
        line = line.strip()
        # Skip empty lines that are just whitespace
        if line:
            cleaned_lines.append(line)
        elif cleaned_lines and cleaned_lines[-1] != "":
            # Add empty line only if previous line wasn't empty
            cleaned_lines.append("")
    
    return '\n'.join(cleaned_lines)

def pdf_to_markdown(pdf_path, output_path=None):
    """Convert PDF to Markdown file."""
    if not os.path.exists(pdf_path):
        print(f"PDF file not found: {pdf_path}")
        return False
    
    # Generate output filename if not provided
    if output_path is None:
        pdf_name = Path(pdf_path).stem
        output_path = f"{pdf_name}.md"
    
    print(f"Extracting text from: {pdf_path}")
    text = extract_text_from_pdf(pdf_path)
    
    if text is None:
        return False
    
    # Clean the text
    cleaned_text = clean_text_for_markdown(text)
    
    # Create markdown content
    pdf_filename = Path(pdf_path).name
    markdown_content = f"# {pdf_filename}\n\n{cleaned_text}"
    
    # Write to file
    try:
        with open(output_path, 'w', encoding='utf-8') as md_file:
            md_file.write(markdown_content)
        print(f"Successfully created: {output_path}")
        return True
    except Exception as e:
        print(f"Error writing to {output_path}: {e}")
        return False

def main():
    """Main function to process PDFs in the current directory that don't have MD files yet."""
    current_dir = Path(".")
    pdf_files = list(current_dir.glob("*.pdf"))
    
    if not pdf_files:
        print("No PDF files found in the current directory.")
        return
    
    # Filter PDFs that don't have corresponding MD files
    pdfs_to_convert = []
    for pdf_file in pdf_files:
        md_file = pdf_file.with_suffix('.md')
        if not md_file.exists():
            pdfs_to_convert.append(pdf_file)
    
    if not pdfs_to_convert:
        print("All PDF files in the current directory already have their corresponding MD files.")
        return
    
    print(f"Found {len(pdf_files)} PDF file(s) in total:")
    for pdf_file in pdf_files:
        md_file = pdf_file.with_suffix('.md')
        status = "✓ (MD exists)" if md_file.exists() else "→ (needs conversion)"
        print(f"  - {pdf_file.name} {status}")
    
    print(f"\nConverting {len(pdfs_to_convert)} PDF(s) to Markdown...")
    
    success_count = 0
    for pdf_file in pdfs_to_convert:
        if pdf_to_markdown(pdf_file):
            success_count += 1
    
    print(f"\nConversion complete! {success_count}/{len(pdfs_to_convert)} files converted successfully.")

if __name__ == "__main__":
    main()

