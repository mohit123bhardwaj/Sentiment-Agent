from typing import List
import re


class SimpleSentimentAnalyzer:
    POSITIVE = ["good", "great", "happy", "love", "excellent", "awesome", "nice", "fantastic", "best", "amazing"]
    NEGATIVE = ["bad", "sad", "hate", "terrible", "awful", "poor", "worst", "horrible", "disappointed"]

    def _tokenize(self, text: str) -> List[str]:
        # simple word tokenizer
        return re.findall(r"\w+'?\w*|\w+", text.lower())

    def analyze(self, text: str) -> dict:
        if not isinstance(text, str) or not text.strip():
            return {
                "sentiment": "Neutral",
                "score": 0.0,
                "key_phrases": [],
                "positive_words": [],
                "negative_words": [],
                "neutral_words": [],
                "detailed": "Positive words: None\nNegative words: None\nNeutral words: None",
            }

        words = self._tokenize(text)
        score = 0
        positive_words: List[str] = []
        negative_words: List[str] = []
        neutral_words: List[str] = []

        for w in words:
            if w in self.POSITIVE:
                score += 1
                if w not in positive_words:
                    positive_words.append(w)
            elif w in self.NEGATIVE:
                score -= 1
                if w not in negative_words:
                    negative_words.append(w)
            else:
                if w not in neutral_words and len(neutral_words) < 10:
                    neutral_words.append(w)

        # Normalize score to [-1, 1]
        if score == 0:
            normalized = 0.0
        else:
            normalized = max(-1.0, min(1.0, score / max(abs(score), 4)))
            # divide by a floor to avoid tiny inputs giving 1.0; adjust as simple heuristic

        sentiment = "Neutral"
        if normalized > 0.2:
            sentiment = "Positive"
        elif normalized < -0.2:
            sentiment = "Negative"

        # Format detailed output
        pos_str = ", ".join(positive_words) if positive_words else "None"
        neg_str = ", ".join(negative_words) if negative_words else "None"
        neu_str = ", ".join(neutral_words[:5]) if neutral_words else "None"
        detailed = f"Positive words: {pos_str}\nNegative words: {neg_str}\nNeutral words: {neu_str}"

        return {
            "sentiment": sentiment,
            "score": round(normalized, 3),
            "key_phrases": positive_words + negative_words,
            "positive_words": positive_words,
            "negative_words": negative_words,
            "neutral_words": neutral_words[:5],
            "detailed": detailed,
        }
