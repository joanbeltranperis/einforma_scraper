from pathlib import Path

BASE_URL = "https://www.einforma.com"
API_BASE = f"{BASE_URL}/ei-api/v101/v2"

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/143.0.0.0 Safari/537.36"
)

# Encoded payload required by the API
PAYLOAD_PARAM = "eyJ2IjoiOC41LjAiLCJlIjoicHJvZCIsImFwcCI6IlNQQSJ9"

FAILED_LOG_FILE = Path("failed_cifs.log")
