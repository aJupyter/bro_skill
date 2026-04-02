#!/usr/bin/env python3
"""
兄弟.skill - Skill 文件管理工具

支持操作：
- list: 列出所有已生成的兄弟 Skill
- info: 显示指定 Skill 的详细信息
- delete: 删除指定 Skill

用法：
    python skill_writer.py --action <action> [options]
"""

import argparse
import json
from pathlib import Path
from datetime import datetime


def list_skills(base_dir):
    """列出所有已生成的 Skill"""
    base = Path(base_dir)
    
    if not base.exists():
        return []
    
    skills = []
    for slug_dir in sorted(base.iterdir()):
        if not slug_dir.is_dir() or slug_dir.name.startswith('.'):
            continue
        
        meta_path = slug_dir / "meta.json"
        if meta_path.exists():
            with open(meta_path, 'r', encoding='utf-8') as f:
                meta = json.load(f)
            skills.append({
                "slug": slug_dir.name,
                "name": meta.get('name', 'Unknown'),
                "relationship": meta.get('profile', {}).get('relationship', 'Unknown'),
                "created_at": meta.get('created_at', 'unknown'),
                "updated_at": meta.get('updated_at', 'unknown'),
                "version": meta.get('version', 'v1'),
                "corrections_count": meta.get('corrections_count', 0)
            })
        else:
            # 没有 meta.json，尝试从 SKILL.md 提取
            skill_path = slug_dir / "SKILL.md"
            if skill_path.exists():
                skills.append({
                    "slug": slug_dir.name,
                    "name": slug_dir.name,
                    "relationship": "Unknown",
                    "created_at": "unknown",
                    "updated_at": "unknown",
                    "version": "unknown",
                    "corrections_count": 0
                })
    
    return skills


def print_skills(base_dir):
    """打印 Skill 列表"""
    skills = list_skills(base_dir)
    
    if not skills:
        print("暂无已创建的兄弟 Skill")
        print("\n使用 /create-brother 创建第一个兄弟 Skill")
        return
    
    print(f"已创建 {len(skills)} 个兄弟 Skill:\n")
    
    for skill in skills:
        print(f"👤 {skill['name']} (/{skill['slug']})")
        print(f"   关系：{skill['relationship']}")
        print(f"   版本：{skill['version']}")
        print(f"   创建：{skill['created_at'][:10] if len(skill['created_at']) > 10 else skill['created_at']}")
        if skill['corrections_count'] > 0:
            print(f"   纠正：{skill['corrections_count']} 次")
        print()


def get_skill_info(base_dir, slug):
    """获取指定 Skill 的详细信息"""
    base = Path(base_dir)
    skill_dir = base / slug
    
    if not skill_dir.exists():
        return None
    
    info = {"slug": slug, "directory": str(skill_dir)}
    
    # 读取 meta.json
    meta_path = skill_dir / "meta.json"
    if meta_path.exists():
        with open(meta_path, 'r', encoding='utf-8') as f:
            info["meta"] = json.load(f)
    
    # 检查文件
    files = []
    for f in skill_dir.iterdir():
        if f.is_file() and not f.name.startswith('.'):
            files.append({
                "name": f.name,
                "size": f.stat().st_size,
                "modified": datetime.fromtimestamp(f.stat().st_mtime).isoformat()
            })
    info["files"] = files
    
    # 检查版本
    versions_dir = skill_dir / "versions"
    if versions_dir.exists():
        version_count = len([v for v in versions_dir.iterdir() if v.is_dir()])
        info["version_count"] = version_count
    
    return info


def print_skill_info(base_dir, slug):
    """打印 Skill 详细信息"""
    info = get_skill_info(base_dir, slug)
    
    if not info:
        print(f"❌ Skill 不存在：{slug}")
        return
    
    print(f"📁 {info['directory']}")
    print()
    
    if "meta" in info:
        meta = info["meta"]
        print("【基本信息】")
        print(f"  名称：{meta.get('name', 'Unknown')}")
        print(f"  绰号：{meta.get('slug', 'Unknown')}")
        
        profile = meta.get('profile', {})
        if profile:
            print("\n【个人资料】")
            for key, val in profile.items():
                if val:
                    print(f"  {key}: {val}")
        
        print(f"\n【版本】{meta.get('version', 'unknown')}")
        print(f"【创建时间】{meta.get('created_at', 'unknown')}")
        print(f"【更新时间】{meta.get('updated_at', 'unknown')}")
        print(f"【纠正次数】{meta.get('corrections_count', 0)}")
    
    if "files" in info:
        print("\n【文件】")
        for f in info["files"]:
            print(f"  {f['name']} ({f['size']} bytes)")
    
    if info.get("version_count", 0) > 0:
        print(f"\n【历史版本】{info['version_count']} 个")


def delete_skill(base_dir, slug, dry_run=False):
    """删除指定 Skill"""
    import shutil
    
    base = Path(base_dir)
    skill_dir = base / slug
    
    if not skill_dir.exists():
        print(f"❌ Skill 不存在：{slug}")
        return False
    
    if dry_run:
        print(f"将要删除：{skill_dir}")
        return True
    
    # 确认
    print(f"⚠️  确认删除以下目录？")
    print(f"   {skill_dir}")
    print()
    
    # 统计
    file_count = sum(1 for _ in skill_dir.rglob('*') if _.is_file())
    dir_size = sum(f.stat().st_size for f in skill_dir.rglob('*') if f.is_file())
    
    print(f"   包含 {file_count} 个文件，约 {dir_size / 1024:.1f} KB")
    print()
    print("此操作不可逆！请输入 'yes' 确认删除：")
    
    # 注意：在自动化环境中，这里可能需要特殊处理
    # 简单起见，我们假设用户已经通过其他方式确认
    try:
        confirm = input("> ").strip().lower()
        if confirm != 'yes':
            print("已取消")
            return False
    except EOFError:
        # 非交互模式，直接删除
        pass
    
    shutil.rmtree(skill_dir)
    print(f"✅ 已删除：{skill_dir}")
    return True


def main():
    parser = argparse.ArgumentParser(description="Skill 文件管理工具")
    parser.add_argument("--action", "-a", required=True,
                       choices=["list", "info", "delete"],
                       help="操作类型")
    parser.add_argument("--slug", "-s", default=None, help="兄弟的 slug（info/delete 时必需）")
    parser.add_argument("--base-dir", "-b", default="./brothers", help="基础目录")
    parser.add_argument("--dry-run", action="store_true", help="仅预览，不实际执行")
    
    args = parser.parse_args()
    
    if args.action == "list":
        print_skills(args.base_dir)
    elif args.action == "info":
        if not args.slug:
            print("❌ info 需要指定 --slug")
            return 1
        print_skill_info(args.base_dir, args.slug)
    elif args.action == "delete":
        if not args.slug:
            print("❌ delete 需要指定 --slug")
            return 1
        success = delete_skill(args.base_dir, args.slug, args.dry_run)
        return 0 if success else 1
    
    return 0


if __name__ == "__main__":
    exit(main())
