import httpx
from app.config import settings

async def send_discord_alert(service_name: str, ai_analysis: str):
    if not settings.DISCORD_WEBHOOK_URL:
        print("Discord webhook URL not configured. Skipping alert.")
        return

    formatted_content = f"LogPulse Alert: `{service_name}`\n\n{ai_analysis}"
    if len(formatted_content) > 2000:
        formatted_content = formatted_content[:1990] + "..."

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                settings.DISCORD_WEBHOOK_URL,
                json={"content": formatted_content},
                timeout=5.0
            )
            if response.status_code >= 400:
                print(f"Failed to send alert to Discord: {response.status_code}")
        except Exception as e:
            print(f"Network error sending Discord alert: {e}")