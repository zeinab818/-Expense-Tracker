# Tareeq Expense Tracker 🧾

An AI-powered expense management application built with Python, Streamlit, and Google Gemini.

Tareeq helps field service technicians record and manage expenses using text descriptions or receipt images. The AI extracts structured expense information and stores it in a local SQLite database.

## Features

- **Text-based Expense Extraction:** Enter expense descriptions in natural language.
- **Receipt Image Processing:** Upload receipt images to extract expense details automatically.
- **AI-Powered Extraction:** Uses Google Gemini to identify expense amounts, categories, descriptions, and dates.
- **Structured Data Validation:** Uses Pydantic to validate extracted expense information.
- **Missing Amount Clarification:** Never guesses missing amounts; requests clarification instead.
- **Expense Storage:** Saves expenses in a local SQLite database.
- **Expense Management:** View saved expenses and update amounts after clarification.
- **Error Handling & Retries:** Handles temporary API and connection failures with retry attempts.

## Technologies Used

- Python
- Streamlit
- Google Gemini API
- Google GenAI SDK
- Pydantic
- SQLite
- Pandas
- Pillow
- python-dotenv

## Project Structure

```text
tareeq-expense-tracker/
│
├── app.py
├── ai_service.py
├── database.py
├── expense_schema.py
├── expense_processor.py
├── test_processor.py
├── test_retry.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Installation & Setup

### 1. Clone the Repository

```bash
git clone YOUR_REPOSITORY_URL
cd tareeq-expense-tracker
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate the Virtual Environment

**Windows:**

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure the Gemini API Key

Create a `.env` file in the project root directory:

```env
GEMINI_API_KEY=your_api_key_here
```

Replace `your_api_key_here` with your Google Gemini API key.

**Important:** Never upload your actual `.env` file or expose your API key publicly.

### 6. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

## How It Works

1. The user enters an expense description or uploads a receipt image.
2. The application sends the input to Google Gemini.
3. Gemini extracts the expense information and returns structured JSON data.
4. Pydantic validates the extracted data.
5. The application checks whether any expense requires clarification.
6. The processed expenses are saved in the SQLite database.
7. Users can view saved expenses and provide missing amounts when requested.

## Testing

Run the test scripts using:

```bash
python test_processor.py
python test_retry.py
```

## Security

- API credentials are stored in environment variables.
- The `.env` file is excluded from version control.
- SQL queries use parameterized statements.
- Expense amounts are validated before saving or updating.

## License

This project was developed as part of an Applied AI & GenAI Development assignment.
