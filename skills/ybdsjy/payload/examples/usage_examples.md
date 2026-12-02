# 永久记忆系统 · 使用示例

## 示例1：用户告诉重要信息

**用户输入：**
```
记住我偏好用 Markdown 格式回复
```

**系统行为：**
1. 识别为"用户偏好"类别
2. 追加到 `~/.hermes/memory/MEMORY.md` 的 `## 用户偏好` 章节
3. 同时追加到当日日记 `diary/YYYY-MM-DD.md`

**MEMORY.md 结果：**
```markdown
## 用户偏好
- 2026-05-25：偏好用 Markdown 格式回复
```

---

## 示例2：会话结束自动沉淀

**触发时机：** 会话结束

**系统行为：**
1. 总结本次关键决策
2. 追加到 MEMORY.md 的 `## 重要决策` 章节
3. 记录会话摘要到当日日记

**MEMORY.md 结果：**
```markdown
## 重要决策
- 2026-05-25：决定用 PostgreSQL 而非 MySQL，原因：性能更好
```

---

## 示例3：搜索过去记忆

**用户输入：**
```
记得上次讨论的那个数据库方案是什么？
```

**系统行为：**
1. 搜索 `~/.hermes/memory/MEMORY.md`
2. 搜索 `~/.hermes/memory/diary/*.md`（近期）
3. 搜索 `~/.hermes/memory/archive/*.gz`（如需要）
4. 综合给出答案

**搜索结果：**
```
找到记忆：
- 2026-05-25：决定用 PostgreSQL 而非 MySQL，原因：性能更好
来源：MEMORY.md
```

---

## 示例4：手动追加日记

**命令：**
```bash
python3 scripts/diary.py "[用户]：这个项目用什么数据库好？"
python3 scripts/diary.py "[助手]：我建议用 PostgreSQL，性能更好。"
python3 scripts/diary.py "[用户]：好，就用 PostgreSQL。"
```

**diary/2026-05-25.md 结果：**
```markdown
# 2026-05-25 日记

## 会话摘要
- 主题：项目技术选型
- 关键决策：选用 PostgreSQL
- 未解决问题：

## 对话记录
[用户]：这个项目用什么数据库好？
[助手]：我建议用 PostgreSQL，性能更好。
[用户]：好，就用 PostgreSQL。
```

---

## 示例5：手动归档旧日记

**命令：**
```bash
# 归档30天前的日记（默认）
python3 scripts/diary.py --archive

# 归档60天前的日记
python3 scripts/diary.py --archive 60
```

**结果：**
```
[归档] 2026-04-20.md -> 2026-04-20.gz
[归档] 2026-04-21.md -> 2026-04-21.gz
[归档] 完成，共归档 2 个文件
```

---

## 示例6：写入带分类的记忆

**命令：**
```bash
python3 scripts/archive.py "决定用 PostgreSQL 而非 MySQL" "重要决策"
python3 scripts/archive.py "小M是外部执行助手" "联系人"
```

**MEMORY.md 结果：**
```markdown
## 重要决策
- 2026-05-25：决定用 PostgreSQL 而非 MySQL

## 联系人
- 2026-05-25：小M是外部执行助手
```

---

## 示例7：新会话开始加载记忆

**触发时机：** 新会话开始

**系统行为：**
1. 读取 `~/.hermes/memory/MEMORY.md`
2. 读取当日日记 `diary/YYYY-MM-DD.md`
3. 如当日无日记，读取最近的非归档日记
4. 将记忆内容注入到会话上下文

**效果：**
用户无需重复说明已记住的偏好和项目背景。
