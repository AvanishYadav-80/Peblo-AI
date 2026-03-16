import re
from pypdf import PdfReader

def extract_text_from_pdf(file_path: str) -> str:
    """
    Extracts all text content from a PDF file using PdfReader.
    """
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    return text

def clean_text(text: str) -> str:
    """
    Performs basic text cleaning like removing redundant whitespace.
    """
    # Remove multiple spaces and newlines
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def chunk_text(text: str, chunk_size: int = 1000) -> list:
    """
    Splits text into manageable chunks of approximately 'chunk_size' characters.
    Ensures chunks don't break in the middle of words.
    """
    words = text.split(' ')
    chunks = []
    current_chunk = []
    current_length = 0

    for word in words:
        current_chunk.append(word)
        current_length += len(word) + 1 # +1 for the space

        if current_length >= chunk_size:
            chunks.append(' '.join(current_chunk))
            current_chunk = []
            current_length = 0

    if current_chunk:
        chunks.append(' '.join(current_chunk))

    return chunks
