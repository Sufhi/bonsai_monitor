import requests

def send_notification(webhook_url, message_text, image_path=None):
    """
    Discordの特定チャンネルへメッセージと写真付きで通知を送信する。
    """
    if not webhook_url or webhook_url == "YOUR_DISCORD_WEBHOOK_URL_HERE":
        print("Webhook URL is not set. Skipping Discord notification.")
        return False
        
    data = {
        "content": message_text
    }
    
    try:
        if image_path:
            with open(image_path, "rb") as file_data:
                files = {"file": (image_path, file_data, "image/jpeg")}
                response = requests.post(webhook_url, data=data, files=files)
        else:
            response = requests.post(webhook_url, json=data)
            
        response.raise_for_status()
        return True
    except Exception as e:
        print(f"Discord notification failed: {e}")
        return False
