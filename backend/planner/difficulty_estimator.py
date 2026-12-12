import re

DIFFICULTY_KEYWORDS = {
    "hard": ["advanced", "optimization", "algorithms", "theory", "complex", "pca", "svd", "proof"],
    "medium": ["analysis", "design", "implementation", "methods", "clustering"],
    "easy": ["introduction", "basics", "overview", "simple"],
}

def estimate_difficulty(topic):
    for level, words in DIFFICULTY_KEYWORDS.items():
        if any(re.search(r"\b" + re.escape(word) + r"\b", topic, re.I) for word in words):
            return level
    return "medium"
