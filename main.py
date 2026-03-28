import os
import json
from modules.camera import capture_photo
from modules.image_utils import get_latest_image, resize_image, cleanup_old_files
from modules.gemini_api import analyze_bonsai_growth
from modules.discord_bot import send_notification

def load_config(filepath="config.json"):
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)

def main():
    print("--- 盆栽見守りシステム 開始 ---")
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    config_path = os.path.join(script_dir, "config.json")
    
    if not os.path.exists(config_path):
        print(f"Error: {config_path} が見つかりません。")
        return
        
    config = load_config(config_path)
    images_dir = os.path.join(script_dir, config.get("IMAGES_DIR", "images"))
    temp_dir = os.path.join(script_dir, config.get("TEMP_DIR", "temp"))
    
    os.makedirs(images_dir, exist_ok=True)
    os.makedirs(temp_dir, exist_ok=True)
    
    yesterday_image_full = get_latest_image(images_dir)
    print(f"昨日の画像: {yesterday_image_full if yesterday_image_full else 'なし'}")
    
    print("写真を撮影中...")
    today_image_full = capture_photo(
        images_dir,
        hflip=config.get("FLIP_HORIZONTAL", False),
        vflip=config.get("FLIP_VERTICAL", False)
    )
    print(f"今日の画像: {today_image_full}")
    
    if not today_image_full or not os.path.exists(today_image_full):
        print("撮影エラー: 画像ファイルが生成されませんでした。")
        return

    today_temp = os.path.join(temp_dir, "today_temp.jpg")
    resized_today = resize_image(today_image_full, today_temp)
    # リサイズ失敗等の理由でtemp画像がない場合はオリジナルを使用
    final_today_image = resized_today if os.path.exists(resized_today) else today_image_full
    
    yesterday_temp = None
    final_yesterday_image = None
    if yesterday_image_full and os.path.exists(yesterday_image_full):
        yesterday_temp = os.path.join(temp_dir, "yesterday_temp.jpg")
        resized_yesterday = resize_image(yesterday_image_full, yesterday_temp)
        final_yesterday_image = resized_yesterday if os.path.exists(resized_yesterday) else yesterday_image_full
        
    print("AIで画像を分析中...")
    report = analyze_bonsai_growth(
        api_key=config.get("GEMINI_API_KEY"),
        today_image_path=final_today_image,
        yesterday_image_path=final_yesterday_image
    )
    print(f"分析完了:\n{report}")
    
    print("Discord通知中...")
    # 画像ファイルが本当に存在する場合のみ添付
    image_to_send = final_today_image if os.path.exists(final_today_image) else None
    
    success = send_notification(
        webhook_url=config.get("DISCORD_WEBHOOK_URL"),
        message_text=f"🪴 **本日の盆栽レポート**\n{report}",
        image_path=image_to_send
    )
    
    print("古いファイルを整理中...")
    cleanup_old_files(images_dir, max_files=config.get("MAX_LOCAL_DAYS", 7))
    print("--- 処理完了 ---")

if __name__ == "__main__":
    main()
