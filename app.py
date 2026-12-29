"""Local development entry point (Vercel imports api.index:app)."""
from dotenv import load_dotenv
from api.index import app

load_dotenv()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
