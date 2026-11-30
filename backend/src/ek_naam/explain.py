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
        "dob_match": "The date of birth on your {doc} matches your Aadhaar.",
        "dob_different": (
            "The date of birth on your {doc} ({value}) is different from your Aadhaar ({reference})."
        ),
        "dob_swapped": " The day and month look swapped.",
        "dob_year_only": (
            "Your {doc} shows only the year of birth, so the full date cannot be checked."
        ),
        "dob_unreadable": (
            "We could not read the date of birth on your {doc}. Please retake the photo."
        ),
    },
    "hi": {
        "match": "{doc} पर दर्ज नाम आधार पर दर्ज नाम से बिल्कुल मिलता है।",
        "same_person": (
            "{doc} पर दर्ज नाम ({value}) आधार पर दर्ज नाम ({reference}) से अलग लिखा है। "
            "यह एक ही व्यक्ति का नाम लगता है, लेकिन पोर्टल नामों का सटीक मिलान करता है, "
            "इसलिए आपका आवेदन अटक सकता है।"
        ),
        "unclear": (
            "{doc} पर दर्ज नाम ({value}) आधार पर दर्ज नाम ({reference}) से अलग लिखा है। "
            "हम पक्का नहीं कह सकते कि यह वर्तनी की गलती है। कृपया अपना मूल दस्तावेज़ जाँच लें।"
        ),
        "different_person": (
            "{doc} पर दर्ज नाम ({value}) आधार पर दर्ज नाम ({reference}) से काफ़ी अलग दिखता है। "
            "कृपया जाँच लें कि आपने सही दस्तावेज़ की फ़ोटो ली है।"
        ),
        "fix_binding": "योजना के आधिकारिक FAQ के अनुसार, {change} में नाम का सुधार करवाएँ।",
        "fix_suggestion": "सुझाव: {change} में नाम का सुधार करवाने पर विचार करें।",
        "no_issue": "कोई समस्या नहीं मिली।",
        "dob_match": "{doc} पर दर्ज जन्मतिथि आधार पर दर्ज जन्मतिथि से मिलती है।",
        "dob_different": (
            "{doc} पर दर्ज जन्मतिथि ({value}) आधार पर दर्ज जन्मतिथि ({reference}) से अलग है।"
        ),
        "dob_swapped": " दिन और महीने का क्रम उलटा हो सकता है।",
        "dob_year_only": (
            "{doc} पर केवल जन्म का वर्ष दर्ज है, इसलिए पूरी तारीख़ नहीं जाँची जा सकती।"
        ),
        "dob_unreadable": (
            "{doc} पर दर्ज जन्मतिथि पढ़ी नहीं जा सकी। कृपया फ़ोटो दोबारा लें।"
        ),
    },
}

FIX_TEXT = {
    "Check the spelling on your original document.": None,
    "confirm the account-holder name with the bank before correcting a record": {
        "en": "Confirm the account-holder name with your bank before correcting any record.",
        "hi": "कोई भी रिकॉर्ड बदलने से पहले बैंक से खाताधारक का नाम पक्का कर लें।",
    },
    (
        "verify the correct DOB against official records; if it needs correction, update OTR "
        "and complete e-KYC and face authentication"
    ): {
        "en": (
            "Verify the correct date of birth against official records. If it needs correcting, "
            "update your OTR and complete e-KYC and face authentication."
        ),
        "hi": (
            "सही जन्मतिथि आधिकारिक रिकॉर्ड से जाँच लें। अगर सुधार चाहिए, तो अपना OTR अपडेट करें "
            "और e-KYC व फ़ेस ऑथेंटिकेशन पूरा करें।"
        ),
    },
    (
        "verify the DD/MM order against the original document before correcting any DOB record"
    ): {
        "en": "Check the day/month order on the original document before correcting any record.",
        "hi": "कोई भी रिकॉर्ड बदलने से पहले मूल दस्तावेज़ में दिन/महीने का क्रम जाँच लें।",
    },
}

CHANGE_NAMES = {
    "hi": {"aadhaar": "आधार", "marksheet": "मार्कशीट", "passbook": "पासबुक"},
    "en": {"aadhaar": "Aadhaar", "marksheet": "marksheet", "passbook": "bank passbook"},
}


def show_date(value) -> str:
    if isinstance(value, str) and len(value) == 10 and value[4] == "-" and value[7] == "-":
        return f"{value[8:10]}/{value[5:7]}/{value[:4]}"
    return value or ""


def fix_sentence(fix: dict | None, language: str) -> str:
    if not fix:
        return ""
    t = TEMPLATES[language]
    change = fix["change"]
    if change in CHANGE_NAMES[language]:
        key = "fix_binding" if fix["binding"] else "fix_suggestion"
        return " " + t[key].format(change=CHANGE_NAMES[language][change])
    if change in FIX_TEXT:
        mapped = FIX_TEXT[change]
        return " " + mapped[language] if mapped else ""
    return " " + change


def explain_name(comparison: dict, language: str) -> str:
    t = TEMPLATES[language]
    doc = DOCUMENT_NAMES[language].get(comparison["document"], comparison["document"])
    if comparison["portal"] == "match":
        return t["match"].format(doc=doc)
    text = t[comparison["person"]].format(
        doc=doc, value=comparison["value"], reference=comparison["reference"]
    )
    return text + fix_sentence(comparison.get("fix"), language)


def explain_dob(comparison: dict, language: str) -> str:
    t = TEMPLATES[language]
    doc = DOCUMENT_NAMES[language].get(comparison["document"], comparison["document"])
    status = comparison.get("dob")
    if status == "match":
        return t["dob_match"].format(doc=doc)
    if status == "year_only":
        return t["dob_year_only"].format(doc=doc)
    if status == "unreadable":
        if comparison.get("reference") is None and comparison.get("value") is not None:
            doc = DOCUMENT_NAMES[language]["aadhaar"]
        return t["dob_unreadable"].format(doc=doc)
    if status == "different":
        text = t["dob_different"].format(
            doc=doc,
            value=show_date(comparison.get("value")),
            reference=show_date(comparison.get("reference")),
        )
        if "day_month_swapped" in comparison.get("reasons", []):
            text += t["dob_swapped"]
        return text + fix_sentence(comparison.get("fix"), language)
    return ""


def explain(comparisons: list[dict], language: str) -> str:
    lines = [
        explain_dob(c, language) if c.get("field") == "dob" else explain_name(c, language)
        for c in comparisons
    ]
    lines = list(dict.fromkeys(line for line in lines if line))
    return "\n".join(lines) if lines else TEMPLATES[language]["no_issue"]
