import os
import glob
from PIL import Image

def get_latest_image(directory, exclude_filepath=None):
    """
    ディレクトリ内の最新の画像(今回の撮影画像以外)を返す
    """
    files = glob.glob(os.path.join(directory, "*.jpg"))
    if not files:
        return None
        
    files.sort(key=os.path.getmtime, reverse=True)
    
    for f in files:
        if f != exclude_filepath:
            return f
            
    return None

def resize_image(input_path, output_path, max_size=(1024, 1024)):
    """
    Gemini APIやDiscord用に画像をリサイズする。
    """
    try:
        with Image.open(input_path) as img:
            img.thumbnail(max_size, Image.Resampling.LANCZOS)
            img.save(output_path, "JPEG", quality=85)
        return output_path
    except IOError:
        print(f"Warning: Could not process image {input_path}")
        return input_path

def cleanup_old_files(directory, max_files=5):
    """
    古いファイルを削除して容量を節約する（最新のN個のみ保持）
    """
    files = glob.glob(os.path.join(directory, "*.jpg"))
    if len(files) <= max_files:
        return
        
    files.sort(key=os.path.getmtime)
    for f in files[:-max_files]:
        try:
            os.remove(f)
            print(f"Deleted old file: {f}")
        except Exception as e:
            print(f"Error deleting file {f}: {e}")
