---
name: oral-script-writer
description: >-
  真人口播逐字稿 5 步生成与去 AI 味管线（苏格拉底挖料 → 事实核查 → 双关口定纲 → 原声扩写 → 红队审稿与黑名单代码门禁）。
  当用户想写口播稿、短视频或中视频逐字稿、提词器讲稿，或抛出粗糙念头、大纲、语音速记要求“写成口播稿”“做条视频脚本”“聊聊这个话题”“继续下一篇”时使用。
  触发词包括：写口播稿、口播脚本、逐字稿、提词器稿、录一期口播、按管线写稿、聊聊这个选题。
  不要用于：经典文学原著片段逐句细读、整本电子书拆章讲书稿、纯图文公众号排版，或与口播无关的现成书面文章单次润色（若当前环境装有对应专职 Skill 如 xiyouji-excerpt-angle-planner、chitu-book-talk、tramstop-skill 可提示转交，未安装时直接说明边界）。
---

# 真人口播逐字稿 5 步管线（Oral Script Harness Pipeline）

本 Skill 通过「5 步管线骨架 + 双人工铁闸（✋） + 本地原声规则库（Harness） + 零依赖 Python 代码门禁」，将粗糙念头或几条粗纲打磨成**能直接上提词器开录、像真人张嘴说话的口播逐字稿（默认 500–1100 汉字，约 2.5–5 分钟）**。

---

## 1. 运行模式分流

根据用户输入自动路由，**默认走 P 标准管线模式**，未经授权严禁跳过 `✋` 人工关口直接成稿：

| 用户怎么说 | 运行模式 | 执行路径 |
|---|---|---|
| 抛一个念头或粗纲，说“写篇口播稿 / 聊聊这个话题 / 继续下一篇” | **P 标准管线模式（默认）** | `Step 1 苏格拉底挖料 → [等用户回细节] → Step 2 核查补弹药 → Step 3 定稿大纲 ✋ → Step 4 Harness扩写 → Step 5 红队审稿+代码门禁 ✋` |
| 已同时给出**具体亲身事件细节 + 明确核心立论 + 题眼偏好** | **Q 足料快进模式** | 跳过 Step 1 追问，直入 `Step 2 核查补弹药 → Step 3 定稿大纲 ✋ → Step 4 → Step 5 ✋` |
| 明确说“先帮我捋个大纲 / 给几个开头钩子” | **B 仅大纲模式** | 跑到 `Step 3 定稿大纲 ✋` 交付即止 |
| 明确说“直接写 / 一口气出稿 / 不用问我” | **A 直出模式** | 跳过等待点，读取资产卡内部完成核查、定纲、扩写与 `ai_tone_guard.py` 零拦截校验后一次性交付终稿 |
| 贴出古籍/原著原文要求逐句考据细读，或整本书拆章讲书、纯图文排版 | **越界拒止与分流** | 说明本管线专攻日常原创观点口播；若环境装有专职原著细读/讲书 Skill 则提示转交，否则询问是否脱离本管线按常规需求处理 |

- **篇幅与语速口径**：默认按从容聊天语速（约 **215 字/分钟**）锁定正文字数 **500–1100 汉字**（精悍篇 500–750 字，展开篇 750–1100 字）。若用户指定 1–2 分钟快评，将目标与校验参数切为 `--min-hanzi 300 --max-hanzi 500`；若指定 5–10 分钟深度长单口，切为 `--min-hanzi 1100 --max-hanzi 2200`。
- **个人人设切换**：默认读取 [references/asset-card.md](./references/asset-card.md)；新用户初始化自用人设时，可复制 [references/asset-card.template.md](./references/asset-card.template.md) 覆盖 `asset-card.md`（若不使用默认固定开场白与结束语，跑校验脚本时加 `--no-signature-check`）。

---

## 2. 三条最高铁律与安全边界

1. **无真事不动笔，严禁编造作者经历**：好口播靠真观察和真体感立住。Step 1 优先结合 [references/asset-card.md](./references/asset-card.md) 用苏格拉底反问挖出真实触点；用户没说的个人经历，绝不脑补编故事。
2. **写给耳朵听，不写给眼睛看**：严格遵循 [references/style-guide.md](./references/style-guide.md)。提词器正文零小标题、零列表符、零括号注释 `（…）`、零斜杠 `A/B`，单句连续无标点停顿硬红线 **≤ 32 汉字**；话说明白立刻打句号，严禁段尾画蛇添足或跨篇复读同一套过渡口头禅。
3. **代码门禁不过关绝不交付**：Step 5 必须真实运行 `python3 scripts/ai_tone_guard.py` 扫描定稿文件（严禁口头自称“已去 AI 味”）。只要脚本返回非 0 退出码，必须在内部逐条改写重测，直至 **`PASS (0 拦截)`** 方可展示给用户。

### 失败模式与降级处理（Failure Modes）
- **无联网环境或搜索失败**：不得凭记忆编造研究年份、具体赔偿数字或古籍卷次；在 Step 2 核查表中显式标注 `离线未核实，建议改用纯常识推演`，引导采用零外部典故方案。
- **用户一时想不起亲身案例**：不强逼填表，优先检索 `asset-card.md` 常备素材池或建议采用日常公共观察切入。
- **代码门禁连续 3 次返修仍冲突**（如用户坚持保留某个命中黑名单的原词）：停止静默死循环，列出该条冲突明细交由用户拍板豁免。
- **台账与归档安全边界**：未经用户在 Step 5 明确认可（如“过了”或直接开启“下一篇”默认上一篇通过），不得擅自改写 `history.md` 或 `asset-card.md`；绝不删除 `drafts/` 下已有历史稿件。

---

## 3. 五步管线标准 SOP

各步骤输出格式严格锁定为 [references/output-templates.md](./references/output-templates.md) 中的对应模板。

### Step 1｜苏格拉底挖料（Socratic Interview）
- **必读输入**：用户初始想法 + [references/asset-card.md](./references/asset-card.md) + [history.md](./history.md)（检查近期是否已讲过近似切口或用过同类钩子）。
- **核心动作**：扮演敏锐访谈搭档，用 **4–5 个简短具体的问题**追问：① 固定开场白短题眼（锁定 **2–7 字名词或动宾短语**，严禁完整问句）；② 触发念头的具体生活画面或真实经历；③ 核心概念边界与收尾落刀方向（以及是否需要外部典故）。
- **输出与节奏**：按 `模板 1《苏格拉底追问单》` 输出（≤ 350 字），停下等用户随口回复。

### Step 2｜核查事实补弹药（Fact-Check & Ammo）
- **核心动作**：合并初始念头与追问回复，对涉及的名言、古籍轶事、实验数据、商业事件联网核实：
  - **查错与史料分寸**：拦截无出处伪名言；对后世笔记传闻（如《冷斋夜话》“老妪能解”）标明传闻属性，既防考据党抬杠又显书卷分寸；
  - **零典故纯聊支持**：若用户选择“不引外部典故”，本步聚焦核查行业规则边界与表述严谨性，绝不硬塞百科故事。
- **串联方式**：不单独停顿，与 Step 3 合并交付。

### Step 3｜定稿口播大纲（Outline & Hook Lock）✋ 检查点 1
- **必读输入**：Step 1 素材 + Step 2 核查表 + [history.md](./history.md) + [references/style-guide.md](./references/style-guide.md)。
- **核心动作**：按 `模板 2` 输出：
  1. **一句核心立论** + 目标规格（默认 500–1100 汉字）；
  2. **3 个不同路数的黄金前 3 秒钩子备选**（避开最近两期用过的钩子句式，少用“前阵子/前两天”惯性起手）；
  3. **3–4 层推进骨架**（每层绑定真细节、概念拆解或核实依据）；
  4. **收尾落点设计**。
- **✋ 人工检查点 1（硬停）**：交付《核查表 + 口播定稿大纲》后**立即停止**，等待用户选定钩子并拍板骨架。

### Step 4｜Harness 扩写初稿（Harness Drafting）
- **必读输入**：用户拍板的定稿大纲 + 本地 Harness 三件套：
  - [references/asset-card.md](./references/asset-card.md)（对齐人设与原声母本）
  - [references/style-guide.md](./references/style-guide.md)（斩断句尾蛇足、概念辨析优先、谦抑分寸感、转折问句独立成段）
  - [references/ai-blacklist.txt](./references/ai-blacklist.txt)（黑名单禁用词、结构正则与专属禁用词）
- **核心动作**：一气呵成写出 500–1100 汉字纯口播初稿，无缝送入 Step 5 质检。

### Step 5｜五步红队审稿 + 机械零拦截精修 ✋ 检查点 2
- **必读输入**：Step 4 初稿 + [references/review-rubric.md](./references/review-rubric.md) + 三篇真实校准标杆（[gold-01](./examples/gold-01-目标决定了高度-端到端标杆.md)、[gold-02 结构瘦身对照](./examples/gold-02-看得懂的知识库-用户改定对照标杆.md)、[gold-03 分寸微调对照](./examples/gold-03-举报无力-微调精修标杆.md)）。
- **五道工序闭环**：
  1. **反向大纲诊断**：逐段一句话查跑题、车轱辘话与段尾同义找补尾巴。
  2. **红队真伪漏洞甄别**：只堵听众真会卡住的现实漏洞（如体量落差）；前文概念与实例已自明时，**严禁硬造“可能有人会说”稻草人辩解段**。
  3. **组装双版本草稿落盘**：按 `模板 3` 写入 `drafts/YYYY-MM-DD-<主题>.md`（含 `<!-- SPOKEN_START -->...<!-- SPOKEN_END -->` 纯净提词器版 + 气口重音演绎版）。
  4. **运行确定性代码门禁（必跑）**：
     ```bash
     python3 <skill_dir>/scripts/ai_tone_guard.py --draft <draft_file.md> --history <skill_dir>/history.md
     ```
     凡有任何拦截，局部重写并复测，直至输出 `✅ PASS (0 拦截)`。
  5. **终极四问顺耳复核**：重点核查开头前 3 句、开场白短题眼与结尾最后 2 句。
- **✋ 人工检查点 2（终稿交付与飞轮沉淀）**：
  - 展示【纯净提词器版】+【气口与重音演绎版】+【审稿与机械校验简报】，请用户顺读把关。
  - **飞轮沉淀**：用户指出新的 AI 感别扭词时，立即追加至 [references/ai-blacklist.txt](./references/ai-blacklist.txt) 并重跑校验；用户确认定稿后，运行 `python3 <skill_dir>/scripts/archive_episode.py`（或同步更新 [history.md](./history.md) 与 [references/asset-card.md](./references/asset-card.md)）。

---

## 4. 维护与回归回测纪律

任何时候修改 `references/ai-blacklist.txt` 或 `scripts/ai_tone_guard.py`，**必须同时跑通单元测试与真实语料回测**（确保全部真稿零误伤、历史坏初稿 100% 拦截），详见 [docs/evaluation.md](./docs/evaluation.md)：

```bash
python3 -m unittest discover -s <skill_dir>/scripts -p 'test_*.py' -v
python3 <skill_dir>/scripts/backtest_corpus.py
```
