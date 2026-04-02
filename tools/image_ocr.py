#!/usr/bin/env python3
"""
兄弟.skill - 图片 OCR 工具

从合照、朋友圈截图中提取文字信息。

依赖：
    pip install pillow pytesseract

用法：
    python image_ocr.py --image <path> --output <output_path>
"""

import argparse
from pathlib import Path

try:
    from PIL import Image
    import pytesseract
    HAS_DEPS = True
except ImportError:
    HAS_DEPS = False


def ocr_image(image_path, lang='chi_sim+eng'):
    """
    对图片进行 OCR 识别
    
    Args:
        image_path: 图片路径
        lang: 识别语言，默认简体中文 + 英文
    
    Returns:
        识别出的文字
    """
    if not HAS_DEPS:
        return None, "缺少依赖：请安装 pillow 和 pytesseract\npip install pillow pytesseract\n\n还需要安装 tesseract-ocr 系统包"
    
    try:
        img = Image.open(image_path)
        text = pytesseract.image_to_string(img, lang=lang)
        return text.strip(), None
    except Exception as e:
        return None, f"OCR 失败：{e}"


def process_images(image_paths, output_path):
    """处理多张图片并输出"""
    results = []
    
    for img_path in image_paths:
        print(f"处理图片：{img_path}")
        text, error = ocr_image(img_path)
        
        if error:
            results.append(f"### {img_path}\n错误：{error}\n")
            print(f"  ❌ {error}")
        else:
            results.append(f"### {img_path}\n{text}\n")
            print(f"  ✅ 识别到 {len(text)} 字符")
    
    # 输出
    output_text = "\n".join(results)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(output_text)
    
    return len(image_paths)


def main():
    parser = argparse.ArgumentParser(description="图片 OCR 工具")
    parser.add_argument("--image", "-i", action="append", required=True, help="输入图片路径（可多个）")
    parser.add_argument("--output", "-o", required=True, help="输出文件路径")
    parser.add_argument("--lang", "-l", default='chi_sim+eng', help="识别语言（默认：chi_sim+eng）")
    
    args = parser.parse_args()
    
    if not HAS_DEPS:
        print("❌ 缺少依赖")
        print("\n请安装以下依赖：")
        print("  pip install pillow pytesseract")
        print("\n还需要安装 tesseract-ocr:")
        print("  Ubuntu/Debian: sudo apt-get install tesseract-ocr tesseract-ocr-chi-sim")
        print("  macOS: brew install tesseract tesseract-lang")
        print("  Windows: 下载安装 https://github.com/UB-Mannheim/tesseract/wiki")
        return 1
    
    count = process_images(args.image, args.output)
    print(f"\n✅ 已处理 {count} 张图片，输出到 {args.output}")
    
    return 0


if __name__ == "__main__":
    exit(main())
