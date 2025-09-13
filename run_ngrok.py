from pyngrok import ngrok
import os

# Start ngrok tunnel
public_url = ngrok.connect(8000)
print(f"🚀 Public URL: {public_url}")

# Start Flask app
os.system("python app.py")
