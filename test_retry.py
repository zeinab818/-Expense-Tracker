
from unittest.mock import patch
import httpx2

from ai_service import extract_expenses_from_image


with patch("ai_service.client.models.generate_content") as mock_gemini:

    mock_gemini.side_effect = httpx2.ReadTimeout(
    "Server response timed out"
)

    try:
        extract_expenses_from_image("sample_receipt_test.png")

    except RuntimeError as error:
        print("Error:", error)

    print("Gemini calls:", mock_gemini.call_count)
