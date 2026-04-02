#!/usr/bin/env python3
"""
兄弟.skill - 版本管理工具

支持操作：
- backup: 备份当前版本
- rollback: 回滚到指定版本
- list: 列出所有版本
- diff: 比较版本差异

用法：
    python version_manager.py --action <action> --slug <slug> [options]
"""

import argparse
import json
import shutil
from pathlib import Path
from datetime import datetime


def get_versions_dir(base_dir, slug):
    """获取版本目录路径"""
    return Path(base_dir) / slug / "versions"


def backup_version(base_dir, slug):
    """备份当前版本"""
    versions_dir = get_versions_dir(base_dir, slug)
    brothers_dir = Path(base_dir) / slug
    
    if not brothers_dir.exists():
        print(f"❌ Skill 目录不存在：{brothers_dir}")
        return None
    
    # 读取当前 meta.json 获取版本号
    meta_path = brothers_dir / "meta.json"
    if meta_path.exists():
        with open(meta_path, 'r', encoding='utf-8') as f:
            meta = json.load(f)
        current_version = meta.get('version', 'v1').replace('v', '')
        next_version = str(int(current_version) + 1)
    else:
        # 没有 meta.json，从现有版本数推断
        existing = list(versions_dir.glob("v*")) if versions_dir.exists() else []
        next_version = str(len(existing) + 1)
    
    version_name = f"v{next_version}"
    version_dir = versions_dir / version_name
    
    # 创建版本目录
    version_dir.mkdir(parents=True, exist_ok=True)
    
    # 复制关键文件
    files_to_copy = ["persona.md", "stories.md", "SKILL.md", "meta.json"]
    copied = []
    for fname in files_to_copy:
        src = brothers_dir / fname
        if src.exists():
            shutil.copy2(src, version_dir / fname)
            copied.append(fname)
    
    # 创建版本元数据
    version_meta = {
        "version": version_name,
        "created_at": datetime.now().isoformat(),
        "files": copied,
        "source_meta": meta if meta_path.exists() else None
    }
    
    with open(version_dir / "_version_meta.json", 'w', encoding='utf-8') as f:
        json.dump(version_meta, f, indent=2, ensure_ascii=False)
    
    print(f"✅ 已备份版本 {version_name}")
    print(f"   位置：{version_dir}")
    print(f"   文件：{', '.join(copied)}")
    
    return version_name


def rollback_version(base_dir, slug, version):
    """回滚到指定版本"""
    versions_dir = get_versions_dir(base_dir, slug)
    brothers_dir = Path(base_dir) / slug
    
    version_dir = versions_dir / version
    if not version_dir.exists():
        print(f"❌ 版本不存在：{version}")
        print(f"   可用版本：{list_versions(base_dir, slug)}")
        return False
    
    # 先备份当前版本
    print("正在备份当前版本...")
    backup_version(base_dir, slug)
    
    # 复制版本文件回主目录
    files = list(version_dir.glob("*.md")) + list(version_dir.glob("*.json"))
    for fpath in files:
        if fpath.name == "_version_meta.json":
            continue
        dst = brothers_dir / fpath.name
        shutil.copy2(fpath, dst)
        print(f"  恢复：{fpath.name}")
    
    # 更新 meta.json 的版本号
    meta_path = brothers_dir / "meta.json"
    if meta_path.exists():
        with open(meta_path, 'r', encoding='utf-8') as f:
            meta = json.load(f)
        meta['version'] = version
        meta['updated_at'] = datetime.now().isoformat()
        meta['rolled_back_from'] = meta.get('version', 'unknown')
        meta['rolled_back_at'] = datetime.now().isoformat()
        with open(meta_path, 'w', encoding='utf-8') as f:
            json.dump(meta, f, indent=2, ensure_ascii=False)
    
    print(f"✅ 已回滚到版本 {version}")
    return True


def list_versions(base_dir, slug):
    """列出所有版本"""
    versions_dir = get_versions_dir(base_dir, slug)
    
    if not versions_dir.exists():
        return []
    
    versions = []
    for vdir in sorted(versions_dir.iterdir()):
        if vdir.is_dir() and vdir.name.startswith('v'):
            meta_file = vdir / "_version_meta.json"
            if meta_file.exists():
                with open(meta_file, 'r', encoding='utf-8') as f:
                    meta = json.load(f)
                versions.append({
                    "name": vdir.name,
                    "created_at": meta.get('created_at', 'unknown'),
                    "files": meta.get('files', [])
                })
            else:
                versions.append({
                    "name": vdir.name,
                    "created_at": "unknown",
                    "files": []
                })
    
    return versions


def print_versions(base_dir, slug):
    """打印版本列表"""
    versions = list_versions(base_dir, slug)
    
    if not versions:
        print("暂无历史版本")
        return
    
    print("历史版本：")
    for v in versions:
        print(f"  {v['name']} ({v['created_at']})")
        if v['files']:
            print(f"    文件：{', '.join(v['files'])}")


def main():
    parser = argparse.ArgumentParser(description="版本管理工具")
    parser.add_argument("--action", "-a", required=True, 
                       choices=["backup", "rollback", "list"],
                       help="操作类型")
    parser.add_argument("--slug", "-s", required=True, help="兄弟的 slug")
    parser.add_argument("--version", "-v", default=None, help="版本号（rollback 时必需）")
    parser.add_argument("--base-dir", "-b", default="./brothers", help="基础目录")
    
    args = parser.parse_args()
    
    if args.action == "backup":
        backup_version(args.base_dir, args.slug)
    elif args.action == "rollback":
        if not args.version:
            print("❌ rollback 需要指定 --version")
            return 1
        success = rollback_version(args.base_dir, args.slug, args.version)
        return 0 if success else 1
    elif args.action == "list":
        print_versions(args.base_dir, args.slug)
    
    return 0


if __name__ == "__main__":
    exit(main())
