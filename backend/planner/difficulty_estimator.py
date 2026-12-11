DIFFICULTY_KEYWORDS = {
    "easy": ["introduction", "basics", "overview", "simple"],
    "medium": ["analysis", "design", "implementation", "methods"],
    "hard": ["advanced", "optimization", "algorithms", "theory", "complex"]
}

def estimate_difficulty(topic):
    t = topic.lower()
    for level, words in DIFFICULTY_KEYWORDS.items():
        if any(w in t for w in words):
            return level
    return "medium"
