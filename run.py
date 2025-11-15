from app import create_app

app = create_app()

if __name__ == "__main__":
    with app.app_context():
        app.run(
            debug=True,
            port=8000,
            use_reloader=True,  # Explicitly enable auto-reload
            use_debugger=True   # Explicitly enable debugger
        )