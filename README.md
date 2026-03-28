# meta-learner

基于认知科学的个性化 AI 学习教练。

它知道经过学术验证的学习方法（间隔重复、主动回忆、苏格拉底法、费曼法……），会根据你是谁来选择对你最有效的方法组合，并在实际教学过程中运用这些方法。

## 核心理念

```
知识库（方法论）  ──读取──▶  AI 教练  ◀──读写──  你的学习画像
                            │
                            ▼
                    个性化教学引导
```

- **知识库** 是教练的大脑——只收有认知科学研究证据的学习方法
- **教练** 根据你的画像从知识库中选方法、组合方法、实时引导
- **画像** 通过对话建立，记录你的学习风格、优势、弱点，跨会话持久化

## 项目结构

```
meta-learner/
├── skill/                # Claude Code / OpenClaw Skill（推荐）
│   ├── SKILL.md          # 教练主体
│   └── knowledge-base/   # 方法论知识库
├── knowledge-base/       # 知识库源文件（与 skill 内的同步）
├── coach/                # Python CLI 版本（需要 API key）
└── docs/                 # 设计文档和实现计划
```

## 快速开始

### 方式一：Claude Code Skill（推荐，零配置）

```bash
# 把 skill 目录复制到 Claude Code 的 skills 路径
cp -r meta-learner/skill ~/.claude/skills/meta-learner
```

然后在 Claude Code 中：

```
/meta-learner 我想学 Rust
```

不需要 API key。Claude Code 本身就是 LLM。

### 方式二：OpenClaw Gateway

skill 已部署在 `.agents/skills/meta-learner/`，OpenClaw Gateway 直接可用。

### 方式三：Python CLI（独立运行）

```bash
cd meta-learner/coach
pip install -e ".[dev]"
export ANTHROPIC_API_KEY=sk-...
meta-learner coach
```

## 教练能做什么

### 首次使用：建立画像

教练通过自然对话了解你（不是问卷），3-5 轮后生成画像保存在 `~/.meta-learner/profile.yaml`：

```yaml
learning_goal: "学会 Rust 系统编程"
current_level: beginner
knowledge_type: procedural
cognitive_traits:
  working_memory: moderate
  preferred_input: visual
  abstraction_comfort: low
history:
  strengths: ["类比理解强"]
  weaknesses: ["复习频率不足"]
meta:
  self_regulation: low
  motivation_type: intrinsic
```

### 教学过程：自动切换方法

教练根据上下文自动选择最合适的引导模式：

| 你的状态 | 教练的反应 |
|---------|-----------|
| 说「我懂了」 | 苏格拉底追问：「如果 X 变了，Y 会怎样？」 |
| 学完一个概念 | 费曼检验：「能用日常例子解释给我听吗？」 |
| 练习环节 | 给出略超当前水平的挑战，聚焦薄弱点 |
| 距上次学 ≥ 3 天 | 间隔复习：「还记得上次学的 X 吗？」 |
| 卡住了 | 元认知提示：「卡在哪？概念不清还是操作不熟？」 |
| 新领域入门 | 领域降秩：找到最少的独立生成器 |
| 想深挖一个概念 | 概念深潜：从多个维度拆解 |
| 争议性话题 | 圆桌探索：召唤历史人物辩论 |

### 会话结束：记录和追踪

每次会话后自动保存学习记录到 `~/.meta-learner/history/`，包括概念掌握度和下次复习日期。

## 知识库：收录的学习方法

只收有认知科学/教育心理学研究证据支撑的方法：

| 方法 | 证据 | 适合 |
|------|------|------|
| **间隔重复** Spaced Repetition | 强 | 记忆型知识（词汇、公式） |
| **主动回忆** Active Recall | 强 | 几乎所有场景 |
| 交叉练习 Interleaving | 强 | 区分相似概念 |
| 追问式学习 Elaborative Interrogation | 强 | 理解因果关系 |
| 苏格拉底法 Socratic Method | 强 | 深度理解、暴露盲区 |
| 费曼法 Feynman Technique | 强 | 检验是否真正理解 |
| 刻意练习 Deliberate Practice | 强 | 技能型学习（编程、乐器） |
| 双重编码 Dual Coding | 强 | 抽象概念具象化 |
| 元认知 Metacognition | 强 | 学习规划和自我评估 |
| 适度困难 Desirable Difficulties | 强 | 设计学习难度曲线 |

> 粗体为 Phase 1 已实现，其余在知识库中有规划。

### 每个方法包含

```
methods/<method>/
  README.md          # 一句话 + 核心原理
  evidence.md        # 关键研究、证据评级
  practice-guide.md  # 怎么用
  pitfalls.md        # 常见误区
  combinations.md    # 和其他方法的协同/冲突
  metadata.yaml      # 结构化数据（供教练读取）
```

## 贡献方法论

欢迎 PR 添加新的学习方法。要求：

1. 有学术研究证据（在 `evidence.md` 中列出关键论文）
2. 填写完整的 6 个文件（参考 `spaced-repetition/` 的格式）
3. `metadata.yaml` 中标注证据强度：`strong` / `moderate` / `emerging`

## License

MIT
