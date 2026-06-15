"""
client_requirements_analyzer.py

Reads a client requirement text file, sends it to Google Gemini API for
structured analysis, formats the result, and emails it via Gmail SMTP.

Author: Automation Engineering
"""

import os
import sys
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import smtplib

from dotenv import load_dotenv
from google import genai

# --------------------------------------------------------------------------- #
# Logging configuration
# --------------------------------------------------------------------------- #
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("automation.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)

# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GMAIL_USER = os.getenv("GMAIL_USER")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")

REQUIREMENT_FILE_PATH = "client_requirements.txt"
RECIPIENT_EMAIL = "sarangipratik7@gmail.com"  # Change as needed
GEMINI_MODEL = "gemini-2.5-flash"

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 465  # SSL port


# --------------------------------------------------------------------------- #
# Step 1: Read the client requirement file
# --------------------------------------------------------------------------- #
def read_requirement_file(file_path: str) -> str:
    """
    Reads and returns the content of the client requirement text file.

    Args:
        file_path (str): Path to the .txt file containing client requirements.

    Returns:
        str: Content of the file as a string.

    Raises:
        SystemExit: If the file cannot be found or read.
    """
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read().strip()
        if not content:
            raise ValueError("The requirement file is empty.")
        logger.info("Successfully read requirement file: %s", file_path)
        return content
    except FileNotFoundError:
        logger.error("Requirement file not found: %s", file_path)
        sys.exit(1)
    except (OSError, ValueError) as e:
        logger.error("Error reading requirement file '%s': %s", file_path, e)
        sys.exit(1)


# --------------------------------------------------------------------------- #
# Step 2: Send content to Gemini API for structured analysis
# --------------------------------------------------------------------------- #
def analyze_requirements_with_gemini(requirement_text: str) -> str:
    """
    Sends the client requirement text to Gemini for structured analysis.

    Args:
        requirement_text (str): Raw client requirement text.

    Returns:
        str: Structured analysis text returned by Gemini.

    Raises:
        SystemExit: If the API key is missing or the API call fails.
    """
    if not GEMINI_API_KEY:
        logger.error("GEMINI_API_KEY is missing. Check your .env file.")
        sys.exit(1)

    prompt = f"""
You are a senior business analyst. Analyze the following client requirement
document and produce a structured breakdown with these exact section headers:

1. Functional Requirements
2. Non-functional Requirements
3. Risks
4. Assumptions
5. Questions to Client

Format the output as plain text, using the section headers above followed by
bullet points (use "- " for each bullet). Do not add any extra commentary
outside these sections.

Client Requirement Document:
---
{requirement_text}
---
"""

    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
        )

        if not response or not getattr(response, "text", None):
            raise ValueError("Gemini API returned an empty response.")

        logger.info("Successfully received analysis from Gemini API.")
        return response.text.strip()

    except Exception as e:  # Broad catch: covers network, auth, quota, SDK errors
        logger.error("Gemini API call failed: %s", e)
        sys.exit(1)


# --------------------------------------------------------------------------- #
# Step 3: Format the analysis into an email body
# --------------------------------------------------------------------------- #
def format_email_body(analysis_text: str, source_file: str) -> str:
    """
    Wraps the Gemini analysis text in a readable email body.

    Args:
        analysis_text (str): Structured analysis returned by Gemini.
        source_file (str): Name of the source requirement file (for reference).

    Returns:
        str: Final formatted email body.
    """
    header = (
        f"Automated Requirement Analysis Report\n"
        f"Source File: {source_file}\n"
        f"{'=' * 50}\n\n"
    )
    footer = (
        f"\n\n{'=' * 50}\n"
        f"This report was generated automatically using Google Gemini "
        f"({GEMINI_MODEL}). Please review and validate before sharing "
        f"with the client.\n"
    )
    return header + analysis_text + footer


# --------------------------------------------------------------------------- #
# Step 4: Send the email via Gmail SMTP (App Password)
# --------------------------------------------------------------------------- #
def send_email(subject: str, body: str, to_email: str) -> None:
    """
    Sends an email using Gmail's SMTP server over SSL with an App Password.

    Args:
        subject (str): Email subject line.
        body (str): Email body (plain text).
        to_email (str): Recipient email address.

    Raises:
        SystemExit: If credentials are missing or the SMTP operation fails.
    """
    if not GMAIL_USER or not GMAIL_APP_PASSWORD:
        logger.error("GMAIL_USER or GMAIL_APP_PASSWORD missing. Check your .env file.")
        sys.exit(1)

    message = MIMEMultipart()
    message["From"] = GMAIL_USER
    message["To"] = to_email
    message["Subject"] = subject
    message.attach(MIMEText(body, "plain"))

    try:
        with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT) as server:
            server.login(GMAIL_USER, GMAIL_APP_PASSWORD)
            server.sendmail(GMAIL_USER, to_email, message.as_string())
        logger.info("Email successfully sent to %s", to_email)

    except smtplib.SMTPAuthenticationError as e:
        logger.error("SMTP authentication failed. Check Gmail App Password: %s", e)
        sys.exit(1)
    except smtplib.SMTPException as e:
        logger.error("SMTP error occurred while sending email: %s", e)
        sys.exit(1)
    except OSError as e:
        logger.error("Network error while connecting to SMTP server: %s", e)
        sys.exit(1)


# --------------------------------------------------------------------------- #
# Main orchestration
# --------------------------------------------------------------------------- #
def main() -> None:
    """Main pipeline: read file -> analyze -> format -> email."""
    logger.info("Starting client requirement analysis pipeline.")

    requirement_text = read_requirement_file(REQUIREMENT_FILE_PATH)
    analysis = analyze_requirements_with_gemini(requirement_text)
    email_body = format_email_body(analysis, REQUIREMENT_FILE_PATH)

    subject = f"Requirement Analysis Report - {REQUIREMENT_FILE_PATH}"
    send_email(subject, email_body, RECIPIENT_EMAIL)

    logger.info("Pipeline completed successfully.")


if __name__ == "__main__":
    main()