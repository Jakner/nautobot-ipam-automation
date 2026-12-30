import os
import requests
from dotenv import load_dotenv
load_dotenv()

GITLAB_API = "https://gitlab.com/api/v4"
PROJECT_ID = os.environ["GITLAB_PROJECT_ID"]
TRIGGER_TOKEN = os.environ["GITLAB_TRIGGER_TOKEN"]

def trigger_pipeline():
    resp = requests.post(
        f"{GITLAB_API}/projects/{PROJECT_ID}/trigger/pipeline",
        data={"token": TRIGGER_TOKEN, "ref": "main"},
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()
