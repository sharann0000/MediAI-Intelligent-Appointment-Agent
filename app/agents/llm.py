
from google import genai
from config import GEMINI_API_KEY, GEMINI_MODEL

# Initialize Gemini client
client = genai.Client(api_key=GEMINI_API_KEY)


def test_gemini():
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents="Say hello. You are MediAI, a hospital appointment assistant."
    )

    print("\nGemini response:")
    print(response.text)


if __name__ == "__main__":
    test_gemini()
