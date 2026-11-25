"""Application entry point for WAYGO."""

from backend.api.line_webhook import app

if __name__ == "__main__":
    app.run(port=5000)