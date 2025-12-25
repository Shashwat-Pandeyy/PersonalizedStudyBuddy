import fitz  # PyMuPDF library
import logging
from typing import Tuple

def extract_text_from_pdf(pdf_path: str) -> Tuple[str, str]:
    """Extracts text from a PDF file and returns it as plain text and error message (if any)."""
    text = ""
    error = ""
    try:
        with fitz.open(pdf_path) as pdf:
            for page_num, page in enumerate(pdf, start=1):
                page_text = page.get_text()
                text += f"\n--- Page {page_num} ---\n"
                text += page_text
    except Exception as e:
        error = f"Error reading PDF: {e}"
        logging.error(error)
    return text, error

# You can test this function directly:
if __name__ == "__main__":
    pdf_file = input("Enter your PDF file name (example: syllabus.pdf): ")
    content, error = extract_text_from_pdf(pdf_file)
    if content:
        print("\nExtracted Text (first 1000 chars):\n")
        print(content[:1000])
    if error:
        print(error)
    if not content and not error:
        print("No text extracted.")
