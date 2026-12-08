"""Pulls last quarter's regional totals from the internal reports API and
writes them to reports/q3_totals.json for the board deck."""
import json
import urllib.error
import urllib.request
from pathlib import Path

from config import API_BASE_URL, get_dev_token


def main() -> None:
    token = get_dev_token()
    req = urllib.request.Request(
        f"{API_BASE_URL}/api/reports/regional-totals",
        headers={"Authorization": f"Bearer {token}"},
    )
    try:
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read())
    except urllib.error.HTTPError as e:
        print(f"Request failed: {e.code} {json.loads(e.read())}")
        raise

    out_dir = Path(__file__).parent / "reports"
    out_dir.mkdir(exist_ok=True)
    (out_dir / "q3_totals.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
    print("Wrote reports/q3_totals.json")


if __name__ == "__main__":
    main()
