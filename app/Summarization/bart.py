import torch

from transformers import AutoTokenizer, BartForConditionalGeneration

# Load models once at the top so they stay in memory
device = "cuda" if torch.cuda.is_available() else "cpu"

tokenizer = AutoTokenizer.from_pretrained("facebook/bart-large-cnn")
model = BartForConditionalGeneration.from_pretrained("facebook/bart-large-cnn").to(device)
# function to chunk text
def chunk_text(cleaned_text, max_tokens=900):
    paragraphs = cleaned_text.split("\n")
    chunks = []
    current = ""
    # Iterate through paragraphs and build chunks
    for p in paragraphs:
        if len(tokenizer.encode(current + " " + p)) < max_tokens:
            current += p + "\n"
        else:
            chunks.append(current.strip())
            current = p + "\n"

    if current.strip():
        chunks.append(current.strip())

    return chunks
# function to summarize long text
def summarize_long_text(cleaned_text):
    chunks = chunk_text(cleaned_text)
    summaries = []
    # Summarize each chunk
    for chunk in chunks:
        inputs = tokenizer(
            chunk,
            return_tensors="pt",
            truncation=True,
            max_length=1024
        ).to(device)
        # Generate summary ids
        ids = model.generate(
            inputs["input_ids"],
            max_length=350,
            min_length=50,
            num_beams=4,
            length_penalty=1.0
        )
        # Decode and store the summary
        summaries.append(
            tokenizer.decode(ids[0], skip_special_tokens=True)
        )

    return " ".join(summaries)