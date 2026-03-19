# Precision Copy Checker

A powerful Streamlit web application designed to compare two text inputs for 100% string parity. This tool is built for content creators, translators, and developers who need absolute precision when copying text, ensuring that every single character—including invisible spaces, line breaks, capitalization, and punctuation—matches perfectly.

## Key Features

- **Character-by-Character Comparison:** Uses Python's `difflib` to accurately identify and highlight every discrepancy, no matter how small.
- **Invisible Character Rendering:** Explicitly visualizes spaces as `·` and newlines as `↵`, ensuring that trailing spaces or accidental double-spacing don't go unnoticed.
- **Multilingual & RTL Support:** Automatically detects Arabic and Hebrew characters to seamlessly switch the diff display to a Right-to-Left (RTL) layout. A manual toggle is also provided for full user control.
- **Clear Visualizations:** Side-by-side diff layout with intuitive color coding (Red for deletions/mismatches in the original, Green for additions/mismatches in the copy).
- **Session History:** Keeps a running log of your comparisons (Timestamp, Status, and a snippet of the text) during your active session.
- **Easy Copying:** Provides a dedicated code block of the finalized text for quick, clean copying.

## Installation

1. Ensure you have Python 3.8+ installed.
2. Clone this repository or download the source code.
3. Install the required dependencies:

```bash
pip install streamlit
```

## Usage

To start the application locally, navigate to the directory containing `app.py` and run:

```bash
python3 -m streamlit run app.py
```

The app will open automatically in your default web browser (typically at `http://localhost:8501`).

### How to use the app:
1. Paste your original source text into **Textbox A (Original)**.
2. Paste the text you want to verify into **Textbox B (Copy)**.
3. Click the **Compare** button.
4. Review the "Status" metric and the side-by-side highlighted differences below.
5. Use the "Finalized Text" block to copy the clean, verified text.
6. Check the "Session History" at the bottom to review previous comparisons.

## Technologies Used

- [Streamlit](https://streamlit.io/) - For the web interface.
- `difflib` (Python Standard Library) - For the core text comparison logic.
- Custom HTML/CSS - For fine-grained diff visualization and RTL text direction support.
