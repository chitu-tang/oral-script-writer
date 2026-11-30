# 零 AI 味口播稿管线工作台（Oral Script Writer Skill）

将公众号《用豆包工作 7 步写出没有 AI 味的文章》（空格的键盘 / `build-your-harness`）的核心方法论，按《通用管线设计画布》（4 步法 + AOP + 双人工检查点 + 素材资产卡）完整移植并升级到 **Antigravity** 中。

---

## 一、快速启用（推荐设为当前工作区）

1. 在 Antigravity 中将本目录设为当前活跃工作区（Active Workspace）：
   `/Users/tangchitu/.gemini/antigravity/scratch/oral-script-writer`
   *(目录内已配好 `.agents/skills/oral-script-writer/` 自动发现映射，打开工作区即可直接唤醒 Skill)*
2. 如需全局所有工作区通用，也可将本目录复制或软链至 `~/.gemini/config/skills/oral-script-writer`。

---

## 二、日常怎么用（直接跟 Antigravity 这么说）

| 你的使用场景 | 开场话术示例 | 触发的管线模式 |
|---|---|---|
| **脑子里刚冒出一个念头（最常用）** | `我想录一期口播，聊聊……（随便敲几句碎想法或粘贴语音转写）` | **P 标准 5 步管线**：先苏格拉底反问挖你真事 → 联网核查补弹药 + 出 3 个前 3 秒钩子与定稿大纲（✋等你拍板） → 本地 Harness 扩写 + 红队审稿 + Python 脚本零拦截交付（✋等你顺读定稿） |
| **已经写好了详细笔记或粗纲** | `这是我的详细踩坑笔记，按口播管线帮我核查出大纲：……` | **Q 足料快进模式**：免追问，直出核查表与定稿大纲（✋） |
| **只想先碰撞角度和前 3 秒钩子** | `这个话题帮我跑前 3 步，出个口播大纲和钩子备选` | **B 仅大纲模式** |
| **赶时间想直接看成稿** | `直接写一篇口播稿，不用停下来问我：……` | **A 直出模式**（仍强制跑完 `ai_tone_guard.py` 零拦截校验） |

---

## 三、核心目录与本地 Harness 文件说明

```text
oral-script-writer/
├── SKILL.md                           # 主控管线指令（路由、5步SOP、两条人工关口✋、三条铁律）
├── PIPELINE_CANVAS.md                 # 完整填好的《通用管线设计画布》（4张表 + AOP + 自检）
├── history.md                         # 已定稿口播台账（防近期撞题、防同质开场钩子）
├── drafts/                            # 你的日常口播大纲与成稿归档目录
├── references/                        # 本地写作规则库（Local Harness，越养越像你）
│   ├── asset-card.md                  # ★ 你的素材资产卡（定位、受众痛点、语感样本、常备真事库 S1..Sn）
│   ├── style-guide.md                 # 口播听感规范（5种前3秒钩子、气口呼吸长度、耳朵防歧义）
│   ├── ai-blacklist.txt               # ★ 9大类 AI 腔黑名单（字面词 + regex结构句式 + repeat3复读）
│   ├── review-rubric.md               # 五步对抗式审稿标准（反向大纲、6项把关、红队钢铁人挑刺、终极三问）
│   └── output-templates.md            # 各步骤写死的 O 层输出模板
├── scripts/
│   ├── ai_tone_guard.py               # 确定性机械拦截脚本（扫黑名单、破折号、憋气长句、Markdown残留、字数时长）
│   └── test_ai_tone_guard.py          # 拦截脚本单元测试
└── examples/
    └── gold-01-目标决定了高度-端到端标杆.md  # 真实话题跑通全流程的定稿标杆
```

---

## 四、让它越来越像你的两个日常动作（飞轮）

1. **喂你的真事**：打开 [references/asset-card.md](./references/asset-card.md)，把里面的示范人设和 `S1–S4` 陆续替换成你自己的招牌经历，并贴入 1–2 段你自己录过最满意的口播原话。
2. **攒你的黑名单**：每次改稿只要删掉一个看着不爽的词，直接往 [references/ai-blacklist.txt](./references/ai-blacklist.txt) 底下加一行（或在第 5 步直接跟 Antigravity 说“把 XXX 加进我的黑名单”），从此所有新稿自动拦截。

---

## 五、命令行手动校验与测试

```bash
# 对任意口播稿或交付文档执行 AI 腔与气口机械校验（默认 800-1300 汉字，单句 ≤ 32 汉字）
python3 scripts/ai_tone_guard.py --draft examples/gold-01-目标决定了高度-端到端标杆.md

# 短视频口播（1-2 分钟）自定义字数窗口
python3 scripts/ai_tone_guard.py --draft drafts/my-short.md --min-hanzi 400 --max-hanzi 700

# 运行拦截器单元测试
python3 -m unittest discover -s scripts -p 'test_*.py' -v
```
