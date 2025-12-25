import pytesseract
from PIL import Image
import logging
from typing import Tuple

def extract_text_from_image(image_path: str) -> Tuple[str, str]:
    """
    Extracts text from an image file using OCR and returns it as plain text and error message (if any).
    """
    try:
        img = Image.open(image_path)
        text = pytesseract.image_to_string(img)
        return text, ""
    except Exception as e:
        logging.error(f"Error reading image: {e}")
        return "", f"Error reading image: {e}"

# 🧪 Test directly
if __name__ == "__main__":
    image_file = input("Enter your image file name (example: syllabus.png): ")
    content, error = extract_text_from_image(image_file)
    if content:
        print("\nExtracted Text (first 1000 chars):\n")
        print(content[:1000])
    if error:
        print(error)
    if not content and not error:
        print("No text extracted.")
