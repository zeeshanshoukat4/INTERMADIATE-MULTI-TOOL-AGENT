import requests
import smtplib
from email.mime.text import MIMEText
from config import EMAIL_USER, EMAIL_PASS
from database import save_to_db

def web_search(query: str):
    """
    Searches the web for information using DuckDuckGo.
    
    Args:
        query: The search query to look up.
    """
    url = f"https://api.duckduckgo.com/?q={query}&format=json"
    try:
        res = requests.get(url).json()
        answer = res.get("AbstractText") or "No direct answer found."
        save_to_db(f"Web Search: {query}", answer)
        return answer
    except Exception as e:
        return f"Search failed: {str(e)}"

def save_data(task: str, result: str):
    """
    Saves a specific task and its result to the database for future reference.
    
    Args:
        task: Description of the task performed.
        result: The outcome or data associated with the task.
    """
    try:
        save_to_db(task, result)
        return "Saved to database successfully"
    except Exception as e:
        return f"Failed to save data: {str(e)}"

def send_email(to: str, subject: str, message: str):
    """
    Sends an email to a specified recipient.
    
    Args:
        to: The recipient's email address.
        subject: The subject line of the email.
        message: The body content of the email.
    """
    msg = MIMEText(message)
    msg["Subject"] = subject
    msg["From"] = EMAIL_USER
    msg["To"] = to

    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(EMAIL_USER, EMAIL_PASS)
        server.sendmail(EMAIL_USER, to, msg.as_string())
        server.quit()
        return "Email sent successfully"
    except Exception as e:
        return f"Email failed: {str(e)}"
