"""
run.py – Quick local development server
Usage:  python run.py
"""
import os
from dotenv import load_dotenv

load_dotenv()

from app import app

if __name__ == "__main__":
    port  = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "1") == "1"
    print(f"\n  Touriva is running at  →  http://127.0.0.1:{port}\n")
    app.run(debug=debug, port=port, host="0.0.0.0")
