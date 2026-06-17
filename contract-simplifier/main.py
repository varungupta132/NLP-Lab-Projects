import os
import uuid
from datetime import datetime
from utils.ocr_processor import OCRProcessor
from utils.text_processor import TextProcessor
from utils.embedding_manager import EmbeddingManager
from utils.simplifier import ContractSimplifier

class ContractSimplifierApp:
    def __init__(self):
        self.ocr_processor = OCRProcessor()
        self.text_processor = TextProcessor()
        self.embedding_manager = EmbeddingManager()
        self.simplifier = ContractSimplifier()
        
        # Create directories if they don't exist
        os.makedirs("data/uploaded", exist_ok=True)
        os.makedirs("data/processed", exist_ok=True)
        os.makedirs("data/faiss_index", exist_ok=True)
    
    def process_contract(self, file_path):
        """
        Main method to process a contract file
        """
        # Generate unique ID for this processing session
        session_id = str(uuid.uuid4())
        print(f"Processing contract with session ID: {session_id}")
        
        # Step 1: Extract text using OCR
        print("Step 1: Extracting text with OCR...")
        if file_path.lower().endswith(('.png', '.jpg', '.jpeg')):
            extracted_text = self.ocr_processor.extract_text_from_image(file_path)
        else:
            extracted_text = self.ocr_processor.extract_text_from_pdf(file_path)
        
        if not extracted_text:
            return {"error": "Failed to extract text from document"}
        
        # Save extracted text
        text_path = f"data/processed/{session_id}_extracted.txt"
        self.ocr_processor.save_text(extracted_text, text_path)
        
        # Step 2: Clean and chunk text
        print("Step 2: Cleaning and chunking text...")
        cleaned_text = self.text_processor.clean_text(extracted_text)
        chunks = self.text_processor.split_into_chunks(cleaned_text)
        
        # Step 3: Create embeddings and build FAISS index
        print("Step 3: Creating embeddings and FAISS index...")
        embeddings = self.embedding_manager.create_embeddings(chunks)
        self.embedding_manager.build_faiss_index(embeddings)
        
        # Save index
        index_path = f"data/faiss_index/{session_id}.index"
        self.embedding_manager.save_index(index_path)
        
        # Step 4: Simplify the contract
        print("Step 4: Simplifying contract...")
        simplified_chunks = []
        for i, chunk in enumerate(chunks):
            print(f"Simplifying chunk {i+1}/{len(chunks)}...")
            simplified = self.simplifier.simplify_text(chunk)
            simplified_chunks.append(simplified)
        
        simplified_text = "\n\n".join(simplified_chunks)
        
        # Save simplified text
        simplified_path = f"data/processed/{session_id}_simplified.txt"
        self.ocr_processor.save_text(simplified_text, simplified_path)
        
        # Step 5: Generate summary
        print("Step 5: Generating summary...")
        summary = self.simplifier.summarize_contract(cleaned_text)
        
        # Step 6: Extract key phrases
        print("Step 6: Extracting key phrases...")
        key_phrases = self.text_processor.extract_key_phrases(cleaned_text)
        
        return {
            "session_id": session_id,
            "original_text": extracted_text,
            "simplified_text": simplified_text,
            "summary": summary,
            "key_phrases": key_phrases,
            "text_path": text_path,
            "simplified_path": simplified_path,
            "index_path": index_path
        }
    
    def query_contract(self, session_id, question):
        """
        Query the processed contract with a question
        """
        # Load index
        index_path = f"data/faiss_index/{session_id}.index"
        if not os.path.exists(index_path):
            return {"error": "Session ID not found"}
        
        self.embedding_manager.load_index(index_path)
        
        # Search for relevant chunks
        results = self.embedding_manager.search_similar(question)
        
        # Simplify the most relevant chunk
        if results:
            most_relevant = results[0]['chunk']
            simplified_answer = self.simplifier.simplify_text(most_relevant)
            
            return {
                "question": question,
                "relevant_content": most_relevant,
                "simplified_answer": simplified_answer
            }
        else:
            return {"error": "No relevant content found"}