import re
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords

# Download NLTK data (run once)
nltk.download('punkt')
nltk.download('stopwords')

class TextProcessor:
    def __init__(self):
        self.stop_words = set(stopwords.words('english'))
    
    def clean_text(self, text):
        """
        Clean and preprocess text
        """
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s.,;:!?()-]', '', text)
        
        return text.strip()
    
    def split_into_chunks(self, text, chunk_size=512, overlap=50):
        """
        Split text into manageable chunks for processing
        """
        words = word_tokenize(text)
        chunks = []
        
        for i in range(0, len(words), chunk_size - overlap):
            chunk = ' '.join(words[i:i + chunk_size])
            chunks.append(chunk)
            
            if i + chunk_size >= len(words):
                break
        
        return chunks
    
    def extract_key_phrases(self, text, max_phrases=10):
        """
        Extract key phrases from text (simple implementation)
        """
        words = word_tokenize(text)
        words = [word for word in words if word.lower() not in self.stop_words and len(word) > 2]
        
        # Simple frequency-based approach
        freq_dist = nltk.FreqDist(words)
        return [word for word, freq in freq_dist.most_common(max_phrases)]