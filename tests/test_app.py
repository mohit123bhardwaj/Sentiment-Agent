from app import analyze_request


def test_analyze_returns_expected_structure():
    payload, status_code = analyze_request({"text": "I love this amazing product!"})

    assert status_code == 200
    assert payload["sentiment"] == "Positive"
    assert -1.0 <= payload["score"] <= 1.0
    assert isinstance(payload["key_phrases"], list)
    assert payload["key_phrases"]


def test_analyze_accepts_raw_string_input():
    payload, status_code = analyze_request("I hate this terrible service")

    assert status_code == 200
    assert payload["sentiment"] == "Negative"
    assert payload["score"] < 0


def test_empty_text_returns_400():
    payload, status_code = analyze_request({"text": "   "})

    assert status_code == 400
    assert "error" in payload
