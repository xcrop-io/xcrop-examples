"""Run python country_trends.py JP for a single 100-credit lookup."""
import json
import os
import sys
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


def main():
    if len(sys.argv) != 2 or not sys.argv[1].strip():
        sys.exit("Provide a country name or two-letter code")
    key = os.getenv("XCROP_API_KEY")
    if not key:
        sys.exit("Set XCROP_API_KEY first")
    query = urlencode({"country": sys.argv[1].strip()})
    request = Request("https://xcrop.io/api/v2/trending?" + query,
                      headers={"Authorization": "Bearer " + key})
    try:
        with urlopen(request, timeout=45) as response:
            page = json.load(response)
    except HTTPError as error:
        sys.exit(f"Trend lookup failed with HTTP {error.code}")
    print(json.dumps({"country": page["meta"]["country_label"],
                      "topics": page["data"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
