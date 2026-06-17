import os
import pytesseract
from pdf2image import convert_from_path
from PIL import Image
import io

class OCRProcessor:
    def __init__(self):
        # Set Tesseract path if needed (varies by OS)
        # pytesseract.pytesseract.tesseract_cmd = r'/usr/bin/tesseract'
        pass
    
    def extract_text_from_pdf(self, pdf_path):
        """
        Extract text from PDF using OCR
        """
        try:
            # Convert PDF to images
            images = convert_from_path(pdf_path)
            
            full_text = ""
            for i, image in enumerate(images):
                # Extract text from each page
                text = pytesseract.image_to_string(image)
                full_text += f"--- Page {i+1} ---\n{text}\n\n"
            
            return full_text
        except Exception as e:
            print(f"Error in OCR processing: {e}")
            return None
    
    def extract_text_from_image(self, image_path):
        """
        Extract text from image file
        """
        try:
            image = Image.open(image_path)
            text = pytesseract.image_to_string(image)
            return text
        except Exception as e:
            print(f"Error in image OCR processing: {e}")
            return None
    
    def save_text(self, text, output_path):
        """
        Save extracted text to file
        """
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(text)
            return True
        except Exception as e:
            print(f"Error saving text: {e}")
            return False