import google.generativeai as genai
import time
from google.api_core import exceptions
from config import GEMINI_API_KEY
from tools import web_search, save_data, send_email
from database import init_db

# Init DB
init_db()

# Configure Gemini
genai.configure(api_key=GEMINI_API_KEY)

# Define tools for Native Function Calling
tools_list = [web_search, save_data, send_email]

# Updated models based on 2026 availability
MODELS_TO_TRY = [
    "models/gemini-3.1-pro-preview",
    "models/gemini-3.1-flash-lite-preview",
    "models/gemini-3-pro-preview",
    "models/gemini-flash-latest",
    "models/gemini-pro-latest",
    "models/gemini-2.5-flash",
    "models/gemini-2.5-pro",
    "models/gemini-2.0-flash-lite",
    "models/gemini-2.0-flash",
]

def run_agent(user_input):
    max_retries = 3
    base_delay = 2
    error_messages = []

    for model_name in MODELS_TO_TRY:
        try:
            # Initialize model with tools
            model = genai.GenerativeModel(
                model_name=model_name,
                tools=tools_list
            )
            
            # Start a chat session to handle multi-turn tool calls if needed
            chat = model.start_chat(enable_automatic_function_calling=True)
            
            for attempt in range(max_retries):
                try:
                    response = chat.send_message(user_input)
                    return response.text
                except exceptions.ResourceExhausted:
                    wait_time = base_delay * (2 ** attempt)
                    if attempt < max_retries - 1:
                        time.sleep(wait_time)
                        continue
                    else:
                        error_messages.append(f"{model_name}: Quota exhausted (ResourceExhausted)")
                        break
                except exceptions.InvalidArgument as e:
                    if "API key not valid" in str(e):
                        return f"❌ Error: Invalid API Key. Please check your .env file and ensure GEMINI_API_KEY is correct."
                    error_messages.append(f"{model_name}: Invalid Argument - {str(e)}")
                    break
                except exceptions.NotFound:
                    error_messages.append(f"{model_name}: 404 Not Found (Model may be deprecated or unavailable)")
                    break
                except Exception as e:
                    error_messages.append(f"{model_name}: {type(e).__name__} - {str(e)}")
                    break
            
        except Exception as e:
            error_messages.append(f"Model init failed for {model_name}: {str(e)}")
    
    debug_info = "\n".join(error_messages)
    return f"❌ Error: All models failed or exhausted quota.\nDetails:\n{debug_info}"

if __name__ == "__main__":
    # ANSI escape codes for colors and styling
    CYAN = "\033[96m"
    BOLD = "\033[1m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    MAGENTA = "\033[95m"
    RESET = "\033[0m"
    
    print(f"\n{MAGENTA}{BOLD}╔══════════════════════════════════════╗{RESET}")
    print(f"{MAGENTA}{BOLD}║      🚀 MULTI TOOL AGENT STARTED     ║{RESET}")
    print(f"{MAGENTA}{BOLD}╚══════════════════════════════════════╝{RESET}")
    print(f"{YELLOW}Type '{BOLD}exit{RESET}{YELLOW}' to quit.{RESET}")
    
    while True:
        # Added a newline before the prompt for better separation
        print(f"\n{CYAN}{BOLD}┌──( You ){RESET}")
        user = input(f"{CYAN}{BOLD}└─> {RESET}")
        
        if user.lower() == "exit":
            print(f"\n{YELLOW}Exiting... Goodbye! 👋{RESET}\n")
            break

        print(f"\n{GREEN}{BOLD}🤖 Thinking...{RESET}")
        result = run_agent(user)
        print(f"\n{GREEN}{BOLD}🔧 Result:{RESET}\n{result}")
