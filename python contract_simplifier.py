import sys
import os
import torch
import nltk
from nltk import sent_tokenize
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

nltk.download('punkt', quiet=True)

# ---- CONFIG ----
MODEL_NAME = "t5-small"   # try "t5-base" or "facebook/bart-large-cnn" for stronger results
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
MAX_TOKENS = 512
BATCH = 4
# ----------------

def chunk_sentence_by_tokens(tokenizer, sentence, max_tokens):
    """Split long sentences into smaller chunks if they exceed model limit."""
    tokens = tokenizer.encode(sentence, add_special_tokens=False)
    if len(tokens) <= max_tokens:
        return [sentence]
    words = sentence.split()
    chunks, current = [], []
    for w in words:
        current.append(w)
        est = len(tokenizer.encode(" ".join(current), add_special_tokens=False))
        if est >= max_tokens:
            last = current.pop()
            chunks.append(" ".join(current))
            current = [last]
    if current:
        chunks.append(" ".join(current))
    return chunks

def simplify_batch(model, tokenizer, texts, device, max_length=256):
    inputs = ["simplify: " + t for t in texts]
    enc = tokenizer(inputs, truncation=True, padding=True, return_tensors="pt").to(device)
    outputs = model.generate(
        **enc,
        max_length=max_length,
        num_beams=4,
        early_stopping=True,
        no_repeat_ngram_size=3,
    )
    return [tokenizer.decode(o, skip_special_tokens=True, clean_up_tokenization_spaces=True) for o in outputs]

def simplify_text(model, tokenizer, text, device):
    paragraphs = text.split("\n\n")
    simplified_paragraphs = []

    for para in paragraphs:
        para = para.strip()
        if not para:
            simplified_paragraphs.append("")
            continue

        sentences = sent_tokenize(para)
        sentence_chunks = []
        for i, s in enumerate(sentences):
            chunks = chunk_sentence_by_tokens(tokenizer, s, max_tokens=MAX_TOKENS-50)
            for c in chunks:
                sentence_chunks.append((i, c))

        simplified_sentences = []
        i = 0
        while i < len(sentence_chunks):
            batch = sentence_chunks[i:i+BATCH]
            texts = [c for (_, c) in batch]
            outs = simplify_batch(model, tokenizer, texts, device, max_length=MAX_TOKENS//4)
            for idx, out in enumerate(outs):
                simplified_sentences.append((batch[idx][0], out))
            i += BATCH

        merged = {}
        for orig_idx, stext in simplified_sentences:
            merged.setdefault(orig_idx, []).append(stext)

        final_sentences = []
        for j in range(len(sentences)):
            chunks = merged.get(j, [])
            final_sentences.append(" ".join(chunks) if chunks else sentences[j])

        simplified_paragraphs.append(" ".join(final_sentences))

    return "\n\n".join(simplified_paragraphs)

def main():
    if len(sys.argv) < 3:
        print("Usage: python contract_simplifier.py input_contract.txt simplified_contract.txt")
        sys.exit(1)

    input_path, output_path = sys.argv[1], sys.argv[2]
    if not os.path.exists(input_path):
        print(f"Input file not found: {input_path}")
        sys.exit(1)

    print("Loading model:", MODEL_NAME)
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME).to(DEVICE)

    with open(input_path, "r", encoding="utf-8") as f:
        text = f.read()

    print("Simplifying...")
    simplified = simplify_text(model, tokenizer, text, DEVICE)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(simplified)

    print("Done! Simplified contract saved to:", output_path)

if __name__ == "__main__":
    main()
