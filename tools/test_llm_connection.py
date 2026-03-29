import os
import requests
import sys

def test_ollama_connection(base_url="http://localhost:11434"):
    print(f"Testing local Ollama connection at {base_url}...")
    try:
        response = requests.get(f"{base_url}/api/tags")
        if response.status_code == 200:
            models = response.json().get('models', [])
            print(f"âœ… Ollama Connection Successful! Found {len(models)} models.")
            return {"status": "success", "message": f"Found {len(models)} models."}
        else:
            print(f"âŒ Ollama Connection Failed. Status: {response.status_code}")
            return {"status": "error", "message": f"Failed with status: {response.status_code}"}
    except requests.exceptions.ConnectionError:
        print("âŒ Ollama not running or reachable.")
        return {"status": "error", "message": "Ollama not running or reachable."}
    except Exception as e:
        print(f"âŒ Error connecting to Ollama: {e}")
        return {"status": "error", "message": str(e)}

def test_groq_connection(api_key):
    print("Testing GROQ connection...")
    try:
        response = requests.get(
            "https://api.groq.com/openai/v1/models",
            headers={"Authorization": f"Bearer {api_key}"}
        )
        if response.status_code == 200:
            print("âœ… GROQ Connection Successful!")
            return {"status": "success", "message": "GROQ Connection Successful!"}
        else:
            print(f"âŒ GROQ Connection Failed. Status: {response.status_code}")
            return {"status": "error", "message": f"Failed with status: {response.status_code}"}
    except Exception as e:
        print(f"âŒ Error connecting to GROQ: {e}")
        return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    provider = os.environ.get("LLM_PROVIDER", "Ollama")
    if provider.upper() == "GROQ":
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            print("❌ GROQ API Key missing.")
            sys.exit(1)
        test_groq_connection(api_key)
    else:
        ollama_url = os.environ.get("OLLAMA_URL", "http://localhost:11434")
        test_ollama_connection(ollama_url)
