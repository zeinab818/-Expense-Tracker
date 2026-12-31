from ai_service import extract_expenses_from_image

try:
    result = extract_expenses_from_image("sample_receipt_test.png")

    print("Receipt Processing Successful!")
    print(result.model_dump())

except RuntimeError as error:
    print("Gemini Error:", error)