from google import genai
from PIL import Image
import os

def analyze_bonsai_growth(api_key, today_image_path, yesterday_image_path=None):
    """
    Gemini APIを使用して盆栽の画像を分析する。
    """
    if not api_key or api_key == "YOUR_GEMINI_API_KEY_HERE" or api_key == "":
        return "⚠️ Gemini APIキーが未設定です。"
        
    try:
        # 新しいSDKによるクライアントの初期化
        client = genai.Client(api_key=api_key)
        
        prompt = """
        あなたは盆栽の健康状態を見守る専門家です。
        提供された画像を分析してください。
        （画像が2枚ある場合、1枚目が昨日、2枚目が今日の写真です。若干の位置ズレは無視してください）
        
        ・昨日からの変化（成長しているか、花が咲いているか）
        ・健康状態（葉が枯れていないか、土が乾いていないか）
        
        明るいトーンの日本語で100文字以内でレポートを作成してください。
        """
        
        contents = [prompt]
        
        if yesterday_image_path and os.path.exists(yesterday_image_path):
            try:
                img_yesterday = Image.open(yesterday_image_path)
                contents.append("【昨日の写真】")
                contents.append(img_yesterday)
            except Exception:
                pass
        
        if today_image_path and os.path.exists(today_image_path):
            img_today = Image.open(today_image_path)
            contents.append("【今日の写真】")
            contents.append(img_today)
        else:
            return "分析対象の画像が見つかりません。"
            
        # 安定していて賢い最新推奨モデルを使用
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=contents
        )
        return response.text.strip()
        
    except Exception as e:
        print(f"Gemini API Error: {e}")
        return f"⚠️ 画像解析エラー: {e}"
