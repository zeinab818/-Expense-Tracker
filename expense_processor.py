
from ai_service import extract_expenses, extract_expenses_from_image
from database import save_expense, update_expense_amount


def process_expense_message(message: str):
    """Extract expenses from a message and save them to the database."""

    extraction = extract_expenses(message)

    for expense in extraction.expenses:
        save_expense(expense)

    return extraction
def process_expense_message(message: str):
    extraction = extract_expenses(message)
    for expense in extraction.expenses:
        save_expense(expense)
    return extraction

def process_expense_clarification(expense_id: int, amount: float):
    """Update an existing expense after receiving its clarified amount."""

    update_expense_amount(expense_id, amount)

    return {
        "success": True,
        "message": f"Expense #{expense_id} updated successfully.",
        "amount": amount
    }

def process_expense_image(image_path: str):
    """Extract expenses from a receipt image and save them."""

    extraction = extract_expenses_from_image(image_path)

    for expense in extraction.expenses:
        save_expense(expense)

    return extraction