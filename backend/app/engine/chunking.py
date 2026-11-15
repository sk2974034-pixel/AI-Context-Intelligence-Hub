import re
from typing import Any, Dict, List, Optional
from app.core.config import settings

class ChunkingEngine:
    def __init__(self, chunk_size: Optional[int] = None, chunk_overlap: Optional[int] = None):
        self.chunk_size = chunk_size or settings.chunk_size
        self.chunk_overlap = chunk_overlap or settings.chunk_overlap

    def chunk_text(self, text: str, strategy: str = "recursive") -> List[str]:
        if not text:
            return []

        strategy = strategy.lower()
        if strategy == "fixed":
            return self._fixed_size_chunking(text)
        elif strategy == "paragraph":
            return self._paragraph_chunking(text)
        elif strategy == "sentence":
            return self._sentence_chunking(text)
        elif strategy in ["sliding_window", "sliding"]:
            return self._sliding_window_chunking(text)
        else:
            return self._recursive_chunking(text)

    def chunk_text_with_metadata(
        self, 
        text: str, 
        strategy: str = "recursive", 
        base_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Chunks text and returns structured dicts with rich chunk metadata.
        """
        chunks = self.chunk_text(text, strategy=strategy)
        results = []
        current_offset = 0
        
        for idx, content in enumerate(chunks):
            # Try to find start offset in original text
            start_idx = text.find(content[:50], current_offset) if len(content) >= 50 else text.find(content, current_offset)
            if start_idx == -1:
                start_idx = current_offset
            end_idx = start_idx + len(content)
            current_offset = max(current_offset, start_idx + len(content) - self.chunk_overlap)

            meta = {
                "chunk_index": idx,
                "strategy": strategy,
                "char_count": len(content),
                "start_char": start_idx,
                "end_char": end_idx,
            }
            if base_metadata:
                meta.update(base_metadata)

            results.append({
                "content": content,
                "metadata": meta
            })

        return results

    def _fixed_size_chunking(self, text: str) -> List[str]:
        chunks = []
        start = 0
        step = max(1, self.chunk_size - self.chunk_overlap)
        while start < len(text):
            end = min(start + self.chunk_size, len(text))
            chunks.append(text[start:end])
            if end == len(text):
                break
            start += step
        return chunks

    def _paragraph_chunking(self, text: str) -> List[str]:
        paragraphs = re.split(r'\n\s*\n', text)
        results = []
        for p in paragraphs:
            cleaned = p.strip()
            if not cleaned:
                continue
            if len(cleaned) > self.chunk_size:
                results.extend(self._recursive_chunking(cleaned))
            else:
                results.append(cleaned)
        return results

    def _sentence_chunking(self, text: str) -> List[str]:
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return self._merge_pieces([s.strip() for s in sentences if s.strip()])

    def _sliding_window_chunking(self, text: str) -> List[str]:
        """
        Sliding window over words/tokens to prevent word-boundary truncation.
        """
        words = text.split()
        if not words:
            return []

        # Approximate word window and stride from character limits (avg 5 chars per word + space = 6 chars)
        window_words = max(1, self.chunk_size // 6)
        overlap_words = max(0, min(window_words - 1, self.chunk_overlap // 6))
        step_words = max(1, window_words - overlap_words)

        chunks = []
        start = 0
        while start < len(words):
            end = min(start + window_words, len(words))
            chunk_str = " ".join(words[start:end])
            chunks.append(chunk_str)
            if end == len(words):
                break
            start += step_words
        return chunks

    def _recursive_chunking(self, text: str) -> List[str]:
        if len(text) <= self.chunk_size:
            return [text.strip()] if text.strip() else []

        paragraphs = re.split(r'\n\s*\n', text)
        chunks = []
        current_chunk = ""

        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            if len(para) > self.chunk_size:
                sentences = re.split(r'(?<=[.!?])\s+', para)
                for sent in sentences:
                    sent = sent.strip()
                    if not sent:
                        continue
                    if len(sent) > self.chunk_size:
                        fixed_chunks = self._fixed_size_chunking(sent)
                        for fc in fixed_chunks:
                            if len(current_chunk) + len(fc) + 1 > self.chunk_size:
                                if current_chunk:
                                    chunks.append(current_chunk.strip())
                                current_chunk = fc
                            else:
                                current_chunk += (" " if current_chunk else "") + fc
                    else:
                        if len(current_chunk) + len(sent) + 1 > self.chunk_size:
                            if current_chunk:
                                chunks.append(current_chunk.strip())
                            current_chunk = sent
                        else:
                            current_chunk += (" " if current_chunk else "") + sent
            else:
                if len(current_chunk) + len(para) + 2 > self.chunk_size:
                    if current_chunk:
                        chunks.append(current_chunk.strip())
                    current_chunk = para
                else:
                    current_chunk += ("\n\n" if current_chunk else "") + para

        if current_chunk:
            chunks.append(current_chunk.strip())

        return chunks

    def _merge_pieces(self, pieces: List[str]) -> List[str]:
        chunks = []
        current_chunk = ""
        for piece in pieces:
            if len(current_chunk) + len(piece) + 1 > self.chunk_size:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = piece
            else:
                current_chunk += (" " if current_chunk else "") + piece
        if current_chunk:
            chunks.append(current_chunk.strip())
        return chunks
