
import os
import tempfile

import streamlit as st

from database import initialize_database, get_all_expenses

from expense_processor import (
    process_expense_message,
    process_expense_image,
    process_expense_clarification
)


# -----------------------------------
# Page Configuration
# -----------------------------------

st.set_page_config(
    page_title="Tareeq Expense Tracker",
    page_icon="🧾",
    layout="wide"
)


# -----------------------------------
# Initialize Database
# -----------------------------------

initialize_database()


# -----------------------------------
# Application Header
# -----------------------------------

st.title("🧾 Tareeq Expense Tracker")

st.write("AI-powered expense management system")

st.divider()


# -----------------------------------
# Add New Expense
# -----------------------------------

st.header("Add New Expense")

expense_message = st.text_area(
    "Describe your expenses",
    placeholder="Example: I spent 120 EGP on fuel and 50 EGP on parking...",
    height=150
)

process_button = st.button(
    "Process Expense",
    type="primary"
)


# -----------------------------------
# Process Expense Message
# -----------------------------------

if process_button:

    if not expense_message.strip():

        st.warning("Please enter an expense description.")

    else:

        try:

            with st.spinner("AI is analyzing your expenses..."):

                extraction = process_expense_message(expense_message)

            if extraction.expenses:

                st.success("Expenses processed and saved successfully!")

                for expense in extraction.expenses:

                    st.write("---")

                    st.write(f"Category: {expense.category}")

                    st.write(f"Description: {expense.description}")

                    if expense.amount is not None:

                        st.write(
                            f"Amount: {expense.amount} {expense.currency}"
                        )

                    else:

                        st.warning("Amount needs clarification.")

                        st.write(expense.clarification_question)

            else:

                st.info("No expenses were found.")

        except Exception as error:

            st.error(f"Something went wrong: {error}")


# -----------------------------------
# Upload Receipt
# -----------------------------------

st.divider()

st.header("Upload Receipt")

uploaded_file = st.file_uploader(
    "Choose a receipt image",
    type=["png", "jpg", "jpeg"],
    help="Upload a receipt image to extract expenses automatically."
)

if uploaded_file is not None:

    st.image(
        uploaded_file,
        caption="Uploaded Receipt",
        use_container_width=True
    )

    process_receipt_button = st.button("Process Receipt")

    if process_receipt_button:

        image_path = None

        try:

            # Create a temporary image file
            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=os.path.splitext(uploaded_file.name)[1]
            ) as temp_file:

                temp_file.write(uploaded_file.getbuffer())

                image_path = temp_file.name

            # Extract and save expenses
            with st.spinner("AI is analyzing your receipt..."):

                extraction = process_expense_image(image_path)

            if extraction.expenses:

                st.success("Receipt processed and expenses saved!")

                for expense in extraction.expenses:

                    st.write("---")

                    st.write(f"Category: {expense.category}")

                    st.write(f"Description: {expense.description}")

                    if expense.amount is not None:

                        st.write(
                            f"Amount: {expense.amount} {expense.currency}"
                        )

                    else:

                        st.warning("Amount needs clarification.")

                        st.write(expense.clarification_question)

            else:

                st.info("No expenses were found in this receipt.")

        except Exception as error:

            st.error(f"Something went wrong: {error}")

        finally:

            # Delete temporary image file
            if image_path and os.path.exists(image_path):

                os.remove(image_path)


# -----------------------------------
# Clarify Missing Expense Amounts
# -----------------------------------

st.divider()

st.header("Clarify Missing Amounts")

all_expenses = get_all_expenses()

pending_expenses = [
    expense for expense in all_expenses
    if expense["needs_clarification"]
]

if pending_expenses:

    selected_expense = st.selectbox(
        "Select an expense that needs clarification",

        options=pending_expenses,

        format_func=lambda expense: (
            f"#{expense['id']} - {expense['description']}"
        )
    )

    st.write(
        f"AI Question: {selected_expense['clarification_question']}"
    )

    clarified_amount = st.number_input(
        "Enter the correct amount (EGP)",
        min_value=0.01,
        step=1.0
    )

    if st.button("Submit Clarification"):

        try:

            process_expense_clarification(
                selected_expense["id"],
                clarified_amount
            )

            st.success("Expense amount updated successfully!")

            st.rerun()

        except Exception as error:

            st.error(f"Something went wrong: {error}")

else:

    st.info("No expenses need clarification.")


# -----------------------------------
# Saved Expenses
# -----------------------------------

st.divider()

st.header("Saved Expenses")

expenses = get_all_expenses()

if expenses:

    st.dataframe(
        expenses,
        use_container_width=True,
        hide_index=True
    )

else:

    st.info("No expenses saved yet.")
