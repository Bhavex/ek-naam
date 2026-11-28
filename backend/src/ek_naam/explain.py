DOCUMENT_NAMES = {
    "hi": {"aadhaar": "आधार", "marksheet": "मार्कशीट", "passbook": "पासबुक"},
    "en": {"aadhaar": "Aadhaar", "marksheet": "marksheet", "passbook": "bank passbook"},
}

TEMPLATES = {
    "en": {
        "match": "The name on your {doc} matches your Aadhaar exactly.",
        "same_person": (
            "The name on your {doc} ({value}) is written differently from your Aadhaar "
            "({reference}). It looks like the same person, but the portal compares names "
            "strictly, so your application may be rejected."
        ),
        "unclear": (
            "The name on your {doc} ({value}) is written differently from your Aadhaar "
            "({reference}). We cannot tell if this is a spelling mistake. Please check your "
            "original document."
        ),
        "different_person": (
            "The name on your {doc} ({value}) looks quite different from your Aadhaar "
            "({reference}). Please check that you photographed the right document."
        ),
        "fix_binding": "As per the scheme's official FAQ, get the name corrected in your {change}.",
        "fix_suggestion": "Suggestion: consider getting the name corrected in your {change}.",
        "no_issue": "No problems found.",
    },
    "hi": {
        "match": "आपकी {doc} पर नाम आपके आधार से बिल्कुल मिलता है।",
        "same_person": (
            "आपकी {doc} पर नाम ({value}) आपके आधार के नाम ({reference}) से अलग लिखा है। "
            "यह एक ही व्यक्ति का नाम लगता है, लेकिन पोर्टल नाम सख़्ती से मिलाता है, "
            "इसलिए आपका आवेदन अटक सकता है।"
        ),
        "unclear": (
            "आपकी {doc} पर नाम ({value}) आपके आधार के नाम ({reference}) से अलग लिखा है। "
            "हम पक्का नहीं कह सकते कि यह वर्तनी की गलती है। कृपया अपना मूल दस्तावेज़ जाँच लें।"
        ),
        "different_person": (
            "आपकी {doc} पर नाम ({value}) आपके आधार के नाम ({reference}) से काफ़ी अलग दिखता है। "
            "कृपया जाँच लें कि आपने सही दस्तावेज़ की फ़ोटो ली है।"
        ),
        "fix_binding": "योजना के आधिकारिक FAQ के अनुसार, अपने {change} में नाम ठीक करवाएँ।",
        "fix_suggestion": "सुझाव: अपने {change} में नाम ठीक करवाने पर विचार करें।",
        "no_issue": "कोई समस्या नहीं मिली।",
    },
}

CHANGE_NAMES = {
    "hi": {"aadhaar": "आधार", "marksheet": "मार्कशीट", "passbook": "पासबुक"},
    "en": {"aadhaar": "Aadhaar", "marksheet": "marksheet", "passbook": "bank passbook"},
}


def explain_one(comparison: dict, language: str) -> str:
    t = TEMPLATES[language]
    doc = DOCUMENT_NAMES[language].get(comparison["document"], comparison["document"])
    if comparison["portal"] == "match":
        return t["match"].format(doc=doc)
    text = t[comparison["person"]].format(
        doc=doc, value=comparison["value"], reference=comparison["reference"]
    )
    fix = comparison.get("fix")
    if fix:
        change = CHANGE_NAMES[language].get(fix["change"], fix["change"])
        key = "fix_binding" if fix["binding"] else "fix_suggestion"
        text += " " + t[key].format(change=change)
    return text


def explain(comparisons: list[dict], language: str) -> str:
    if not comparisons:
        return TEMPLATES[language]["no_issue"]
    return "\n".join(explain_one(c, language) for c in comparisons)
