"""Production entry point. Configuration errors fail closed, never print credentials."""
from app.main import create_app

app = create_app()
