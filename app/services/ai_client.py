from google import genai
from app.config import settings

client = genai.Client(api_key=settings.GEMINI_API_KEY)


async def analyze_log_error_async(error_message: str, service_name: str) -> str:
    prompt = f"""
    You are an expert DevOps and Reliability Engineer.
    Analyze the following error log from the service '{service_name}':

    "{error_message}"

    Provide a concise breakdown in Markdown format:
    1. **Possible Root Cause**: One sentence explaining why this happened.
    2. **Recommended Action**: Bullet points on how an engineer can fix it quickly.
    """

    response = await client.aio.models.generate_content(
        model='gemini-2.5-flash',
        contents=prompt,
    )

    return response.text