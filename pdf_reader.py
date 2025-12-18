import sys
import os
from pypdf import PdfReader

def extract_text_from_pdf(pdf_path, output_txt_path):
    try:
        reader = PdfReader(pdf_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        
        with open(output_txt_path, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"Successfully extracted text to {output_txt_path}")
    except Exception as e:
        print(f"Error reading PDF: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python pdf_reader.py <pdf_path> [output_path]")
        sys.exit(1)
    
    pdf_path = sys.argv[1]
    if len(sys.argv) >= 3:
        output_path = sys.argv[2]
    else:
        output_path = pdf_path + ".txt"
        
    extract_text_from_pdf(pdf_path, output_path)
