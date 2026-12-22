import os
from dotenv import load_dotenv

load_dotenv()   # lê o .env e coloca as variáveis no ambiente

URL = os.environ["NAUTOBOT_URL"]
HEADERS = {
    "Authorization": f"Token {os.environ['NAUTOBOT_TOKEN']}",
    "Content-Type": "application/json",
    "Accept": "application/json",
}