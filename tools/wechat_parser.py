#!/usr/bin/env python3
"""
兄弟.skill - 微信聊天记录解析工具

支持格式：
- WeChatMsg 导出的 HTML/CSV
- PyWxDump 导出的 SQLite
- 留痕导出的 JSON

用法：
    python wechat_parser.py --file <path> --target <name> --output <output_path>
"""

import argparse
import json
import sqlite3
import csv
import re
from pathlib import Path
from datetime import datetime
from html.parser import HTMLParser


class WeChatHTMLParser(HTMLParser):
    """解析 WeChatMsg 导出的 HTML 文件"""
    
    def __init__(self, target_name=None):
        super().__init__()
        self.target_name = target_name
        self.messages = []
        self.current_sender = None
        self.current_content = ""
        self.in_message = False
        self.in_sender = False
        
    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        if "class" in attrs_dict:
            if "msg-chain" in attrs_dict["class"] or "message" in attrs_dict["class"]:
                self.in_message = True
                self.current_content = ""
            if "nickname" in attrs_dict["class"] or "sender" in attrs_dict["class"]:
                self.in_sender = True
                
    def handle_endtag(self, tag):
        if self.in_sender:
            self.in_sender = False
        if self.in_message and tag == "div":
            self.in_message = False
            if self.current_content.strip():
                self.messages.append({
                    "sender": self.current_sender,
                    "content": self.current_content.strip(),
                    "timestamp": None
                })
            self.current_sender = None
            
    def handle_data(self, data):
        if self.in_sender:
            self.current_sender = data.strip()
        elif self.in_message:
            self.current_content += data


def parse_html(file_path, target_name=None):
    """解析 HTML 格式的微信聊天记录"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    parser = WeChatHTMLParser(target_name)
    parser.feed(content)
    
    messages = parser.messages
    
    # 如果指定了目标人物，过滤出他的消息
    if target_name:
        filtered = []
        for msg in messages:
            if msg["sender"] and target_name.lower() in msg["sender"].lower():
                filtered.append(msg)
        messages = filtered
    
    return messages


def parse_sqlite(file_path, target_name=None):
    """解析 SQLite 格式的微信聊天记录（PyWxDump）"""
    conn = sqlite3.connect(file_path)
    cursor = conn.cursor()
    
    messages = []
    
    try:
        # 尝试不同的表结构
        tables = ["messages", "Message", "CHATMSG"]
        for table in tables:
            try:
                cursor.execute(f"SELECT * FROM {table} LIMIT 1")
                columns = [desc[0] for desc in cursor.description]
                break
            except sqlite3.OperationalError:
                continue
        else:
            raise ValueError("未找到消息表")
        
        # 构建查询
        query = f"SELECT * FROM {table}"
        if target_name:
            # 尝试按发送者过滤
            if "talker" in columns or "sender" in columns:
                col = "talker" if "talker" in columns else "sender"
                query += f" WHERE {col} LIKE ?"
                cursor.execute(query, (f"%{target_name}%",))
            else:
                cursor.execute(query)
        else:
            cursor.execute(query)
        
        rows = cursor.fetchall()
        
        # 映射列名
        for row in rows:
            msg = dict(zip(columns, row))
            messages.append({
                "sender": msg.get("talker") or msg.get("sender") or msg.get("name"),
                "content": msg.get("content") or msg.get("text") or msg.get("message"),
                "timestamp": msg.get("timestamp") or msg.get("createTime") or msg.get("create_time")
            })
            
    except Exception as e:
        print(f"解析 SQLite 失败：{e}")
    finally:
        conn.close()
    
    return messages


def parse_json(file_path, target_name=None):
    """解析 JSON 格式的微信聊天记录（留痕等）"""
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    messages = []
    
    # 适配不同工具的导出格式
    if isinstance(data, list):
        chat_list = data
    elif isinstance(data, dict):
        chat_list = data.get("messages") or data.get("chats") or data.get("data") or []
    else:
        return messages
    
    for item in chat_list:
        sender = item.get("sender") or item.get("from") or item.get("name") or item.get("user")
        content = item.get("content") or item.get("text") or item.get("message")
        timestamp = item.get("timestamp") or item.get("time") or item.get("date")
        
        if content:
            messages.append({
                "sender": sender,
                "content": str(content),
                "timestamp": timestamp
            })
    
    # 过滤目标人物
    if target_name:
        filtered = []
        for msg in messages:
            if msg["sender"] and target_name.lower() in msg["sender"].lower():
                filtered.append(msg)
        messages = filtered
    
    return messages


def parse_csv(file_path, target_name=None):
    """解析 CSV 格式的微信聊天记录"""
    messages = []
    
    with open(file_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            sender = row.get("sender") or row.get("from") or row.get("name") or row.get("user")
            content = row.get("content") or row.get("text") or row.get("message")
            timestamp = row.get("timestamp") or row.get("time") or row.get("date")
            
            if content:
                messages.append({
                    "sender": sender,
                    "content": str(content),
                    "timestamp": timestamp
                })
    
    # 过滤目标人物
    if target_name:
        filtered = []
        for msg in messages:
            if msg["sender"] and target_name.lower() in msg["sender"].lower():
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
    
    if suffix == ".html" or suffix == ".htm":
        return "html"
    elif suffix == ".db" or suffix == ".sqlite" or suffix == ".sqlite3":
        return "sqlite"
    elif suffix == ".json":
        return "json"
    elif suffix == ".csv":
        return "csv"
    
    # 通过内容检测
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read(1024)
            if content.strip().startswith("{") or content.strip().startswith("["):
                return "json"
            elif "<html" in content.lower() or "<!doctype" in content.lower():
                return "html"
            elif "," in content and "\n" in content:
                return "csv"
    except:
        pass
    
    return "unknown"


def main():
    parser = argparse.ArgumentParser(description="微信聊天记录解析工具")
    parser.add_argument("--file", "-f", required=True, help="输入文件路径")
    parser.add_argument("--target", "-t", default=None, help="目标人物姓名/昵称")
    parser.add_argument("--output", "-o", required=True, help="输出文件路径")
    
    args = parser.parse_args()
    
    # 检测文件格式
    file_format = detect_format(args.file)
    print(f"检测到文件格式：{file_format}")
    
    # 解析
    if file_format == "html":
        messages = parse_html(args.file, args.target)
    elif file_format == "sqlite":
        messages = parse_sqlite(args.file, args.target)
    elif file_format == "json":
        messages = parse_json(args.file, args.target)
    elif file_format == "csv":
        messages = parse_csv(args.file, args.target)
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
