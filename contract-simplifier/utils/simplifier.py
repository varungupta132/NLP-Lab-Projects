

from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM
import re

class ContractSimplifier:
    def __init__(self, model_name="t5-small"):
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
        self.summarizer = pipeline("summarization", model=model_name, tokenizer=model_name)
        
        # Dictionary of legal terms and their simplified explanations
        self.legal_terms = {
            "hereinafter": "later in this document",
            "heretofore": "before now",
            "wherein": "in which",
            "whereas": "considering that",
            "hereby": "by this means",
            "herein": "in this document",
            "hereafter": "after this point",
            "hereof": "of this",
            "pursuant to": "according to",
            "notwithstanding": "despite",
            "indemnify": "compensate for harm or loss",
            "force majeure": "unavoidable circumstances",
            "liability": "legal responsibility",
            "warranty": "promise about product condition",
            "arbitration": "resolving disputes outside court",
            "jurisdiction": "authority to make legal decisions",
            "confidentiality": "keeping information private",
            "breach": "violation of agreement",
        }
    
    def simplify_text(self, text, max_length=512):
        """
        Simplify text using T5 model
        """
        try:
            # Preprocess text
            text = self.replace_legal_terms(text)
            
            # Split into sentences if text is too long
            if len(text.split()) > 400:
                sentences = text.split('. ')
                simplified_sentences = []
                
                for sentence in sentences:
                    if len(sentence.split()) > 5:  # Only simplify substantial sentences
                        simplified = self._simplify_sentence(sentence)
                        simplified_sentences.append(simplified)
                    else:
                        simplified_sentences.append(sentence)
                
                return '. '.join(simplified_sentences) + '.'
            else:
                return self._simplify_sentence(text)
                
        except Exception as e:
            print(f"Error in simplification: {e}")
            return text
    
    def _simplify_sentence(self, sentence):
        """
        Simplify a single sentence
        """
        try:
            # Prepare text for T5 (add prefix for simplification task)
            input_text = "simplify: " + sentence
            
            # Tokenize
            inputs = self.tokenizer.encode(input_text, return_tensors="pt", max_length=512, truncation=True)
            
            # Generate simplification
            outputs = self.model.generate(
                inputs, 
                max_length=512, 
                min_length=30, 
                length_penalty=2.0, 
                num_beams=4, 
                early_stopping=True
            )
            
            # Decode and return
            simplified = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            return simplified
            
        except Exception as e:
            print(f"Error simplifying sentence: {e}")
            return sentence
    
    def replace_legal_terms(self, text):
        """
        Replace legal jargon with simpler terms
        """
        for term, explanation in self.legal_terms.items():
            # Use regex to replace whole words only
            pattern = r'\b' + term + r'\b'
            text = re.sub(pattern, explanation, text, flags=re.IGNORECASE)
        return text
    
    def summarize_contract(self, text, max_length=150, min_length=40):
        """
        Generate a summary of the contract
        """
        try:
            # Split text into chunks if too long
            if len(text) > 1024:
                chunks = [text[i:i+1024] for i in range(0, len(text), 1024)]
                summaries = []
                
                for chunk in chunks:
                    summary = self.summarizer(chunk, max_length=max_length, min_length=min_length, do_sample=False)
                    summaries.append(summary[0]['summary_text'])
                
                return " ".join(summaries)
            else:
                summary = self.summarizer(text, max_length=max_length, min_length=min_length, do_sample=False)
                return summary[0]['summary_text']
                
        except Exception as e:
            print(f"Error in summarization: {e}")
            return "Summary not available."