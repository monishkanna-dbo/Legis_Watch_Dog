import re
from typing import Optional


def clean_text(text: Optional[str]) -> str:
    """
    Clean raw PDF-extracted text for storage and LLM usage.

    - Removes null bytes
    - Fixes broken whitespace
    - Removes excessive newlines
    - Strips page numbers
    - Normalizes spacing
    """

    if not text:
        return ""

    # Remove null characters
    text = text.replace("\x00", "")

    # Normalize Windows/Mac line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Remove common PDF page numbers (e.g. "Page 1", "1")
    text = re.sub(r"\n\s*Page\s+\d+\s*\n", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"\n\s*\d+\s*\n", "\n", text)

    # Remove repeated whitespace
    text = re.sub(r"[ \t]+", " ", text)

    # Remove excessive newlines (more than 2 → 2)
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Strip leading/trailing whitespace
    text = text.strip()

    return text


def normalize_for_embedding(text: Optional[str]) -> str:
    """
    Additional normalization specifically for embeddings.
    Makes text slightly more compact and consistent.
    """

    if not text:
        return ""

    text = clean_text(text)

    # Lowercase for better embedding consistency
    text = text.lower()

    # Remove special characters except punctuation
    text = re.sub(r"[^\w\s.,;:!?()\-\n]", "", text)

    return text.strip()


def truncate_text(text: str, max_chars: int = 12000) -> str:
    """
    Safely truncate text to avoid LLM token overflow.
    """
    if not text:
        return ""

    return text[:max_chars].strip()