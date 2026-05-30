from app import create_app

app = create_app()

if __name__ == "__main__":
    try:
        from waitress import serve
        print("Starting production server on http://localhost:8080 ...")
        serve(app, host="0.0.0.0", port=8080)
    except ImportError:
        print("Waitress not installed. Running standard development server...")
        app.run(debug=False, port=8080)
