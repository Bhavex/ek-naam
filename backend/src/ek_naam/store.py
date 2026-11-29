import time
from datetime import datetime, timezone

from . import config

_table = None


def get_table():
    global _table
    if _table is None:
        import boto3

        _table = boto3.resource("dynamodb", region_name=config.REGION).Table(config.RESULTS_TABLE)
    return _table


def summarize(check_id: str, result: dict, expires_epoch: int) -> dict:
    return {
        "checkId": check_id,
        "scheme": result["scheme"],
        "language": result["explanation"]["language"],
        "expiresAtEpoch": expires_epoch,
        "comparisons": [
            {
                "document": c["document"],
                "field": c["field"],
                "portal": c.get("portal"),
                "person": c.get("person"),
                "dob": c.get("dob"),
                "reasons": c.get("reasons", []),
            }
            for c in result["comparisons"]
        ],
    }


def save_result(check_id: str, result: dict, table=None) -> str:
    expires_epoch = int(time.time()) + config.RESULT_TTL_SECONDS
    (table or get_table()).put_item(Item=summarize(check_id, result, expires_epoch))
    return datetime.fromtimestamp(expires_epoch, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
