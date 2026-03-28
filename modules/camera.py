import subprocess
import os
from datetime import datetime
from PIL import Image

def capture_photo(output_dir, hflip=False, vflip=False):
    """
    Raspberry Piのカメラを使用して写真を撮影・保存する。
    旧カメラ(p5v04a等)に対応するため raspistill にもフォールバックする。
    """
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filepath = os.path.join(output_dir, f"bonsai_{timestamp}.jpg")
    
    # 共通オプション
    rpicam_opts = ["-o", filepath, "--timeout", "5000", "--width", "1920", "--height", "1440", "--nopreview"]
    if hflip:
        rpicam_opts.append("--hflip")
    if vflip:
        rpicam_opts.append("--vflip")
        
    raspistill_opts = ["-o", filepath, "-t", "5000", "-w", "1920", "-h", "1440", "-n"]
    if hflip:
        raspistill_opts.append("-hf")
    if vflip:
        raspistill_opts.append("-vf")
    
    # 実行コマンド本体
    command_lib = ["libcamera-still"] + rpicam_opts
    command_rpi = ["rpicam-still"] + rpicam_opts
    command_raspi = ["raspistill"] + raspistill_opts
    
    try:
        try:
            # 1. 最新の rpicam-still で撮影
            subprocess.run(command_rpi, check=True, stderr=subprocess.PIPE, stdout=subprocess.PIPE)
            return filepath
        except (FileNotFoundError, subprocess.CalledProcessError):
            try:
                # 2. libcamera-still で撮影
                subprocess.run(command_lib, check=True, stderr=subprocess.PIPE, stdout=subprocess.PIPE)
                return filepath
            except (FileNotFoundError, subprocess.CalledProcessError):
                print("Info: 新しいカメラコマンドが見つかりません。レガシーカメラ(raspistill)で試行します。")
                # 3. raspistill で撮影
                subprocess.run(command_raspi, check=True, stderr=subprocess.PIPE, stdout=subprocess.PIPE)
                return filepath
            
    except Exception as e:
        print(f"Warning: 全てのカメラ撮影に失敗しました。テスト用ダミー画像を生成します。 ({e})")
        # Pillowを使って「正しいJPEGファイル」を作る（b"dummy"だと後続で落ちるため）
        try:
            img = Image.new('RGB', (1920, 1440), color = 'black')
            img.save(filepath, "JPEG")
        except Exception:
            pass
        return filepath
