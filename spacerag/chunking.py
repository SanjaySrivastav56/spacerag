import re

import numpy as np

SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9(\"\u201c])")


def split_sentences(text, max_words):
    sentences = []
    for sentence in SENTENCE_END.split(text):
        words = sentence.split()
        for start in range(0, len(words), max_words):
            sentences.append(" ".join(words[start : start + max_words]))
    return sentences


def _boundaries(sentences, embed):
    if embed is None or len(sentences) < 4:
        return set()
    vectors = embed(sentences)
    similarity = np.sum(vectors[:-1] * vectors[1:], axis=1)
    limit = np.percentile(similarity, 25)
    return {index + 1 for index, value in enumerate(similarity) if value <= limit}


def chunk_text(text, max_words=180, min_words=60, overlap_words=40, embed=None):
    sentences = split_sentences(text, max_words - overlap_words)
    if not sentences:
        return []
    breaks = _boundaries(sentences, embed)
    chunks, current, fresh = [], [], 0
    for index, sentence in enumerate(sentences):
        size = sum(len(item.split()) for item in current)
        too_big = size + len(sentence.split()) > max_words
        topic_change = index in breaks and size >= min_words
        if current and fresh and (too_big or topic_change):
            chunks.append(" ".join(current))
            overlap, total = [], 0
            for item in reversed(current):
                total += len(item.split())
                if total > overlap_words:
                    break
                overlap.insert(0, item)
            current, fresh = overlap, 0
            while current and sum(len(item.split()) for item in current) + len(sentence.split()) > max_words:
                current.pop(0)
        current.append(sentence)
        fresh += 1
    if fresh:
        chunks.append(" ".join(current))
    return chunks
