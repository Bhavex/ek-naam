import base64
import json

from ek_naam.handler import compare, lambda_handler

IMAGE = base64.b64encode(b"\xff\xd8\xff\xe0fake-jpeg").decode()


def call(body):
    response = lambda_handler({"body": json.dumps(body)}, None)
    return response["statusCode"], json.loads(response["body"])


def request(**overrides):
    body = {
        "scheme": "pm-usp-csss",
        "language": "hi",
        "documents": [
            {"type": "aadhaar", "image": IMAGE},
            {"type": "marksheet", "image": IMAGE},
        ],
    }
    body.update(overrides)
    return body


def test_missing_aadhaar():
    status, body = call(request(documents=[{"type": "marksheet", "image": IMAGE}]))
    assert status == 400
    assert body["error"] == "missing_aadhaar"


def test_unknown_scheme():
    status, body = call(request(scheme="nsp-other"))
    assert status == 400
    assert body["error"] == "bad_scheme"


def test_duplicate_document():
    docs = [{"type": "aadhaar", "image": IMAGE}, {"type": "aadhaar", "image": IMAGE}]
    status, body = call(request(documents=docs))
    assert status == 400
    assert body["error"] == "bad_documents"


def test_bad_image():
    docs = [{"type": "aadhaar", "image": "not base64!!"}, {"type": "marksheet", "image": IMAGE}]
    status, body = call(request(documents=docs))
    assert status == 400
    assert body["error"] == "bad_image"


def test_too_large():
    big = "A" * (6 * 1024 * 1024)
    status, body = call(request(documents=[{"type": "aadhaar", "image": big}]))
    assert status == 413


def test_undecodable_image_is_bad_image():
    status, body = call(request())
    assert status == 400
    assert body["error"] == "bad_image"


def test_low_confidence_name_cannot_be_classified_as_different_person():
    documents = [
        {
            "type": "aadhaar",
            "fields": {
                "name": {"value": "Ravi Sharma", "reading": "confident"},
                "dob": {"value": None, "reading": "check"},
            },
        },
        {
            "type": "marksheet",
            "fields": {
                "name": {"value": "Aman Gupta", "reading": "check"},
                "dob": {"value": None, "reading": "check"},
            },
        },
    ]

    comparisons = compare("pm-usp-csss", documents)

    assert comparisons[0]["person"] == "unclear"
    assert comparisons[0]["reasons"] == ["near_match_check_original"]


def test_warmup_returns_204_without_reading():
    from ek_naam import handler

    response = handler.lambda_handler({"body": '{"warm": true}'}, None)
    assert response["statusCode"] == 204


def test_aadhaar_alone_has_nothing_to_compare():
    status, body = call(request(documents=[{"type": "aadhaar", "image": IMAGE}]))
    assert status == 400
    assert body["error"] == "nothing_to_compare"


def test_bad_image_names_the_document():
    docs = [{"type": "aadhaar", "image": IMAGE}, {"type": "passbook", "image": "not base64!!"}]
    status, body = call(request(documents=docs))
    assert status == 400
    assert body["document"] == "passbook"


def test_low_confidence_reading_keeps_a_same_person_abbreviation():
    documents = [
        {"type": "aadhaar", "fields": {"name": {"value": "Rahul Kumar Verma", "reading": "confident"}, "dob": {"value": None, "reading": "check"}}},
        {"type": "passbook", "fields": {"name": {"value": "Rahul Kr. Verma", "reading": "check"}, "dob": {"value": None, "reading": "check"}}},
    ]
    comparisons = compare("pm-usp-csss", documents)
    assert comparisons[0]["person"] == "same_person"
    assert comparisons[0]["portal"] == "will_likely_fail"


def test_non_object_json_is_a_client_error():
    for body in ("null", "[]", '{"scheme":"pm-usp-csss","language":"en","documents":[1]}'):
        response = lambda_handler({"body": body}, None)
        assert response["statusCode"] == 400
