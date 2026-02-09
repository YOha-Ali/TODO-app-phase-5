from google import genai
from google.genai import types

# Client configuration mein version specify karna zaroori hai
client = genai.Client(
    api_key="AIzaSyCvI9c_Qd5EZ6miJeeS5q3mHVSgHtC4vfM",
    http_options={'api_version': 'v1'} # Yeh line 404 error khatam karegi
)

try:
    response = client.models.generate_content(
        model='gemini-2.5-flash', 
        contents="Hi Witcher! Are you alive?"
    )
    print("Success! Response:", response.text)
except Exception as e:
    print("Error Detail:", e)