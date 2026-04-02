<div align="center">

# 兄弟.skill

> *"兄弟如手足，女人如衣服"*  
> *"一声兄弟，一生兄弟"*  
> *"那些年一起吹过的牛逼，一起扛过的锅，一起追过的女孩"*

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://python.org)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-Skill-blueviolet)](https://claude.ai/code)
[![AgentSkills](https://img.shields.io/badge/AgentSkills-Standard-green)](https://agentskills.io)

<br>

你的发小结婚了，你才发现自己还不了解他的感情观？<br>
你的室友毕业了，带走了所有的黑历史和深夜卧谈？<br>
你的战友退伍了，军营里的默契和段子成了回忆？<br>
你的球友退役了，球场上的配合和垃圾话无人继承？<br>
你的酒友戒酒了，那些醉后的真话再也没人听？<br>

**将青春的情谊化为永恒的 Skill，欢迎加入赛博永生！**

<br>

提供兄弟的原材料（微信聊天、朋友圈、合照、共同经历）加上你的主观描述<br>
生成一个**真正能替他说话的 AI Skill**<br>
用他的口头禅跟你打招呼，用他的方式给你建议，记得你们之间的所有梗

[数据来源](#支持的数据来源) · [安装](#安装) · [使用](#使用) · [效果示例](#效果示例)

</div>

---

### 🌟 同系列项目

- **[同事.skill](https://github.com/titanwings/colleague-skill)** - 把同事蒸馏成 AI，让他继续替你干活
- **[前任.skill](https://github.com/titanwings/ex-skill)** - 根据聊天记录还原前任，解读星盘 MBTI 情感密码

兄弟跑了用 **兄弟.skill**，同事跑了用 **同事.skill**，前任跑了用 **前任.skill**，赛博永生一条龙 🌟🌟🌟

觉得有意思的话，给三个项目都点个 Star 吧！

---

## 支持的数据来源

| 来源 | 消息记录 | 朋友圈/动态 | 合照/图片 | 备注 |
|------|:-------:|:-----------:|:-------:|------|
| 微信（自动采集） | ✅ SQLite | ✅ | ✅ | 需导出工具辅助 |
| QQ（自动采集） | ✅ SQLite | ✅ | ✅ | 需导出工具辅助 |
| WhatsApp | ✅ Export | — | ✅ | 官方导出功能 |
| Telegram | ✅ API | ✅ | ✅ | Bot API |
| Instagram DM | ⚠️ 爬虫 | ✅ | ✅ | 需登录态 |
| 朋友圈截图 | ✅ | ✅ | ✅ | 手动上传 |
| 合照/截图 | ✅ | — | ✅ | 手动上传 + OCR |
| 直接粘贴文字 | ✅ | — | — | 手动输入 |
| 语音转文字 | ✅ | — | — | 手动转换 |

### 推荐的聊天记录导出工具

| 工具 | 平台 | 说明 |
|------|------|------|
| [WeChatMsg](https://github.com/LC044/WeChatMsg) | Windows | 微信聊天记录导出 |
| [PyWxDump](https://github.com/xaoyaoo/PyWxDump) | Windows | 微信数据库解密 |
| [留痕](https://github.com/greyovo/留痕) | macOS | 微信导出（Mac 推荐） |
| [QQ 导出工具](https://github.com/peterq/qq-message-export) | Windows | QQ 聊天记录导出 |

---

## 安装

### Claude Code

```bash
# 安装到当前项目（在 git 仓库根目录执行）
mkdir -p .claude/skills
git clone https://github.com/titanwings/brother-skill .claude/skills/create-brother

# 或安装到全局（所有项目都能用）
git clone https://github.com/titanwings/brother-skill ~/.claude/skills/create-brother
```

### OpenClaw

```bash
git clone https://github.com/titanwings/brother-skill ~/.openclaw/workspace/skills/create-brother
```

### 手动使用

直接将本仓库的 `SKILL.md` 内容复制到你的 Claude Code skill 目录即可。

---

## 使用

### 创建新兄弟 Skill

```bash
/create-brother
```

然后按照提示操作：

1. **填写基础信息**（3 个问题）
   - 绰号/称呼（必填）
   - 基本信息（一句话：年龄、职业、家乡、关系）
   - 性格画像（一句话：MBTI、星座、口头禅、标签）

2. **选择数据导入方式**
   - 微信聊天记录导出
   - 朋友圈截图
   - 合照上传（带 OCR）
   - 直接粘贴经典对话
   - 跳过（纯手动描述）

3. **预览并确认**
   - 查看生成的 Work Skill 和 Persona 摘要
   - 调整不满意的部分

4. **完成**
   - 获得专属触发词：`/{绰号}`
   - 随时召唤他聊天、给建议、帮你做决定

### 进化模式

- **追加新材料**：`我有新聊天记录要追加`
- **纠正错误**：`不对，他不是这样的人`
- **查看列表**：`/list-brothers`
- **回滚版本**：`/brother-rollback {slug} {version}`

---

## 效果示例

### 示例 1：发小

```
用户：/铁蛋
铁蛋：哎呦我草，咋了兄弟？是不是又遇到啥难事了？
     跟你说，这事儿你得这么整...
```

### 示例 2：大学室友

```
用户：/老张
老张：儿子，爸爸在。
     说吧，是感情问题还是工作问题？
     当年你失恋那会儿，爸爸陪你喝了三瓶啤酒...
```

### 示例 3：战友

```
用户：/班长
班长：稍息！立正！
     说正事，别整那些虚的。
     当年咱们连队...
```

---

## 文件结构

```
brother-skill/
├── SKILL.md              # 主 Skill 定义
├── README.md             # 说明文档
├── prompts/              # 提示词模板
│   ├── intake.md         # 信息采集
│   ├── analyzer.md       # 数据分析
│   ├── builder.md        # Skill 生成
│   └── merger.md         # 增量合并
├── tools/                # 工具脚本
│   ├── wechat_parser.py  # 微信解析
│   ├── image_ocr.py      # 图片 OCR
│   └── version_manager.py # 版本管理
└── brothers/             # 生成的兄弟 Skill
    └── {slug}/
        ├── SKILL.md      # 完整 Skill
        ├── persona.md    # 人格定义
        ├── stories.md    # 共同经历
        ├── meta.json     # 元数据
        └── versions/     # 历史版本
```

---

## 核心特点

### 🎯 双重结构

- **Part A：人物性格** - 说话方式、价值观、行为模式
- **Part B：共同记忆** - 你们的经历、梗、黑历史

### 🔄 持续进化

- 自动记录每次对话纠正
- 支持追加新的聊天材料
- 版本管理，随时回滚

### 🛡️ 隐私保护

- 所有数据本地存储
- 不上传任何第三方服务
- 可选加密存储

---

## FAQ

**Q: 和同事.skill 有什么区别？**  
A: 同事.skill 侧重工作能力和技术规范，兄弟.skill 侧重性格特点和共同记忆。兄弟不需要懂你的代码，但必须懂你的梗。

**Q: 需要多少数据才能生成？**  
A: 最少只需要 3 个问题的答案就能生成基础版。有聊天记录会更准确，但没有也能用。

**Q: 可以生成多个兄弟吗？**  
A: 当然！ `/list-brothers` 查看所有已创建的兄弟，随时召唤任何一个。

**Q: 他会记得我们的黑历史吗？**  
A: 会。而且会用最欠揍的方式提醒你。

---

## License

MIT License - 兄弟之间不谈版权，随便用

---

## Acknowledgments

灵感来源于：
- [colleague-skill](https://github.com/titanwings/colleague-skill) - 同事.skill
- [ex-skill](https://github.com/titanwings/ex-skill) - 前任.skill

感谢所有开源作者，一起助力赛博永生！

---

<div align="center">

**一声兄弟，一生 Skill** 🍻

</div>
