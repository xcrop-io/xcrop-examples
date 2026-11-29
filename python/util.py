import os
import sys

from xcrop import XCropClient


def client() -> XCropClient:
    key = os.environ.get("XCROP_API_KEY")
    if not key:
        sys.exit("Set XCROP_API_KEY first. Get a free key at https://xcrop.io/dashboard")
    return XCropClient(api_key=key)
