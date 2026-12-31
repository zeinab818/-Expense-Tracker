
import time
import os
import httpx2
from PIL import Image
from dotenv import load_dotenv
from google import genai
from google.genai import errors

from expense_schema import ExpenseExtraction


# -----------------------------------
# Configuration
# -----------------------------------

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY was not found in .env")

client = genai.Client(api_key=api_key)

MODEL_NAME = "gemini-3.5-flash-lite"

MAX_RETRIES = 3
RETRY_DELAY = 2

RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


# -----------------------------------
# Gemini Request With Retry
# -----------------------------------

def generate_with_retry(contents, request_name="expense"):
    """
    Send a request to Gemini.
    Retry temporary API and connection errors.
    """

    for attempt in range(MAX_RETRIES):

        try:

            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=contents,
                config={
                    "response_mime_type": "application/json",
                    "response_schema": ExpenseExtraction,
                },
            )

            return response

        except errors.APIError as error:

            # Do not retry permanent errors
            if error.code not in RETRYABLE_STATUS_CODES:

                raise RuntimeError(
                    f"Gemini API error ({error.code}). "
                    "Please check your API configuration and request."
                ) from error

            # Stop after the final attempt
            if attempt == MAX_RETRIES - 1:

                raise RuntimeError(
                    f"Failed to process {request_name} with Gemini "
                    f"after {MAX_RETRIES} attempts."
                ) from error

            time.sleep(RETRY_DELAY)

        except httpx2.TransportError as error:

            # Stop after the final attempt
            if attempt == MAX_RETRIES - 1:

                raise RuntimeError(
                    f"Failed to connect to Gemini while processing "
                    f"{request_name} after {MAX_RETRIES} attempts."
                ) from error

            time.sleep(RETRY_DELAY)


# -----------------------------------
# Validate Gemini Response
# -----------------------------------

def parse_response(response) -> ExpenseExtraction:
    """
    Convert Gemini's response into our Pydantic schema.
    """

    if response.parsed:

        return ExpenseExtraction.model_validate(response.parsed)

    return ExpenseExtraction.model_validate_json(response.text)


# -----------------------------------
# Extract Expenses From Text
# -----------------------------------

def extract_expenses(message: str) -> ExpenseExtraction:
    """
    Extract one or multiple expenses from a technician's message.
    """

    prompt = f"""
    You are an expense extraction assistant for a field services company in Egypt.

    Extract all expenses mentioned in the technician's message.

    Important rules:
    - All expenses use EGP unless another currency is explicitly mentioned.
    - Never invent or guess an amount.
    - If the amount is unclear or missing, set amount to null.
    - If the amount is unclear or missing, set needs_clarification to true.
    - Provide a clarification_question when clarification is needed.
    - Extract multiple expenses separately.
    - Use only the allowed expense categories.
    - Do not treat unrelated numbers as expense amounts.

    Technician's message:
    {message}
    """

    response = generate_with_retry(
        contents=prompt,
        request_name="text expenses"
    )

    return parse_response(response)


# -----------------------------------
# Extract Expenses From Receipt Image
# -----------------------------------

def extract_expenses_from_image(image_path: str) -> ExpenseExtraction:
    """
    Extract expenses from a receipt image using Gemini.
    """

    # Validate receipt image
    try:

        image = Image.open(image_path)
        image.verify()

        image = Image.open(image_path)

    except FileNotFoundError:

        raise ValueError("Receipt image was not found.")

    except Exception:

        raise ValueError("Invalid or corrupted receipt image.")

    image_prompt = """
    Extract all expenses from this receipt.

    Rules:
    - Extract the actual amount from the receipt.
    - Never guess missing or unclear amounts.
    - Use EGP as the default currency.
    - Choose a category from the allowed categories.
    - If the amount is unclear, set it to null.
    - If the amount is unclear, set needs_clarification to true.
    - Extract multiple expenses separately when applicable.
    """

    response = generate_with_retry(
        contents=[
            image_prompt,
            image
        ],
        request_name="receipt"
    )

    return parse_response(response)
