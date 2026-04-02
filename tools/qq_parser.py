#!/usr/bin/env python3
"""
兄弟.skill - QQ 聊天记录解析工具

支持格式：
- QQ 导出工具导出的 JSON/CSV/SQLite

用法：
    python qq_parser.py --file <path> --target <name> --output <output_path>
"""

import argparse
import json
import csv
from pathlib import Path
from datetime import datetime


def parse_json(file_path, target_name=None):
    """解析 JSON 格式的 QQ 聊天记录"""
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    messages = []
    
    # 适配不同工具的导出格式
    if isinstance(data, list):
        chat_list = data
    elif isinstance(data, dict):
        chat_list = data.get("messages") or data.get("chats") or data.get("data") or data.get("msglist") or []
    else:
        return messages
    
    for item in chat_list:
        sender = item.get("sender") or item.get("from") or item.get("name") or item.get("nickname") or item.get("uin")
        content = item.get("content") or item.get("text") or item.get("message")
        timestamp = item.get("timestamp") or item.get("time") or item.get("date")
        
        # 处理 content 是列表的情况（某些导出格式）
        if isinstance(content, list):
            content_parts = []
            for part in content:
                if isinstance(part, dict):
                    if "text" in part:
                        content_parts.append(part["text"])
                    elif "face" in part:
                        content_parts.append("[表情]")
                    elif "image" in part:
                        content_parts.append("[图片]")
                elif isinstance(part, str):
                    content_parts.append(part)
            content = " ".join(content_parts)
        
        if content:
            messages.append({
                "sender": str(sender) if sender else "Unknown",
                "content": str(content),
                "timestamp": timestamp
            })
    
    # 过滤目标人物
    if target_name:
        filtered = []
        for msg in messages:
            if msg["sender"] and (target_name.lower() in msg["sender"].lower() or 
                                  target_name in msg["sender"]):
                filtered.append(msg)
        messages = filtered
    
    return messages


def parse_csv(file_path, target_name=None):
    """解析 CSV 格式的 QQ 聊天记录"""
    messages = []
    
    with open(file_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            sender = row.get("sender") or row.get("from") or row.get("name") or row.get("nickname") or row.get("uin")
            content = row.get("content") or row.get("text") or row.get("message")
            timestamp = row.get("timestamp") or row.get("time") or row.get("date")
            
            if content:
                messages.append({
                    "sender": str(sender) if sender else "Unknown",
                    "content": str(content),
                    "timestamp": timestamp
                })
    
    # 过滤目标人物
    if target_name:
        filtered = []
        for msg in messages:
            if msg["sender"] and (target_name.lower() in msg["sender"].lower() or
                                  target_name in msg["sender"]):
                filtered.append(msg)
        messages = filtered
    
    return messages


def format_output(messages, output_path):
    """格式化输出为文本文件"""
    output_lines = []
    
    for msg in messages:
        sender = msg.get("sender", "Unknown")
        content = msg.get("content", "")
        timestamp = msg.get("timestamp")
        
        if timestamp:
            try:
                if isinstance(timestamp, (int, float)):
                    # Unix 时间戳
                    dt = datetime.fromtimestamp(timestamp / 1000 if timestamp > 1e12 else timestamp)
                    time_str = dt.strftime("%Y-%m-%d %H:%M:%S")
                else:
                    time_str = str(timestamp)
                output_lines.append(f"[{time_str}] {sender}: {content}")
            except:
                output_lines.append(f"{sender}: {content}")
        else:
            output_lines.append(f"{sender}: {content}")
    
    output_text = "\n".join(output_lines)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(output_text)
    
    return len(messages)


def detect_format(file_path):
    """自动检测文件格式"""
    path = Path(file_path)
    suffix = path.suffix.lower()
    
    if suffix == ".json":
        return "json"
    elif suffix == ".csv":
        return "csv"
    elif suffix in [".db", ".sqlite", ".sqlite3"]:
        return "sqlite"
    
    # 通过内容检测
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read(1024)
            if content.strip().startswith("{") or content.strip().startswith("["):
                return "json"
            elif "," in content and "\n" in content:
                return "csv"
    except:
        pass
    
    return "unknown"


def main():
    parser = argparse.ArgumentParser(description="QQ 聊天记录解析工具")
    parser.add_argument("--file", "-f", required=True, help="输入文件路径")
    parser.add_argument("--target", "-t", default=None, help="目标人物姓名/昵称/QQ 号")
    parser.add_argument("--output", "-o", required=True, help="输出文件路径")
    
    args = parser.parse_args()
    
    # 检测文件格式
    file_format = detect_format(args.file)
    print(f"检测到文件格式：{file_format}")
    
    # 解析
    if file_format == "json":
        messages = parse_json(args.file, args.target)
    elif file_format == "csv":
        messages = parse_csv(args.file, args.target)
    elif file_format == "sqlite":
        print("⚠️  SQLite 格式需要额外依赖，请使用 JSON 或 CSV 格式导出")
        return 1
    else:
        print(f"不支持的文件格式：{args.file}")
        return 1
    
    print(f"解析到 {len(messages)} 条消息")
    
    # 输出
    count = format_output(messages, args.output)
    print(f"已输出 {count} 条消息到 {args.output}")
    
    return 0


if __name__ == "__main__":
    exit(main())
