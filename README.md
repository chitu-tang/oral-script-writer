<div align="center">

# oral-script-writer | 真人口播稿 5 步管线

> *「不替你编故事，只把你的真念头问透、查准、按呼吸切顺——过不了黑名单代码门禁的稿子，绝不端上你的提词器。」*

[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-oral--script--writer-blueviolet)](SKILL.md)
[![skills.sh](https://skills.sh/b/chitu-tang/oral-script-writer)](https://skills.sh/chitu-tang/oral-script-writer)
[![Python 3 Stdlib](https://img.shields.io/badge/Python%203-Zero%20Deps-blue)](scripts/ai_tone_guard.py)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**把几句粗糙念头打磨成能直接上提词器开录、零塑料味、单句不憋气的真人口播逐字稿（零 API Key · 7 道确定性代码门禁）**

[看真实效果](#效果示例) · [快速开始](#快速开始) · [触发方式](#触发方式) · [它和同类有什么不同](#它和同类有什么不同) · [安全边界](#安全边界) · [验证与回测](#验证与测试)

</div>

---

## 它解决什么问题

你脑子里刚冒出一个不错的选题，顺手丢给 AI 说“帮我写篇口播稿”。三秒后屏幕吐出一篇千字文：开头是“在当今时代”，中间是“从三个维度拆解”，满屏破折号与三十多字不换气的书面长句。你往提词器前一坐，念到第三句自己先尴尬得关掉了摄像头。

问题不在模型笨，而在普通写稿方式跳过了两件要命的事：**它手里没有你的真事，只能拿排比句凑字数；写完也没有一把铁尺子把书面套话拦在门外。**

`oral-script-writer` 换了一套工匠式的 5 步管线：动笔前先做**苏格拉底反问**把你的亲身细节逼出来，再联网核查史实与数据防翻车，经你拍板钩子与大纲后，读取你的本地原声母本扩写，最后强制过一遍零依赖 Python 拦截器（[ai_tone_guard.py](scripts/ai_tone_guard.py)）——黑名单、问句题眼、超 32 字憋气长句、排版残留有一项不过，自动回炉重改。

---

## 效果示例

### 1. 真实实战前后对比：砍掉 195 字“伪口语水词”（源自 [gold-02 对照标杆](examples/gold-02-看得懂的知识库-用户改定对照标杆.md)）

```diff
- 这话刚听着挺新鲜，可我琢磨了一下，觉得只说对了一半。
+ 这话听着挺新鲜，可是我仔细想想，觉得只说对了一半。

  为什么说只对了一半呢？因为一个真正好用的知识库，既是给 AI 看的，也是给我自己看的。
- 两头都得照顾到，少了一头都转不起来。（❌ 段尾同义找补蛇足，已立规斩断）

- 现在很多人每天让知识库自己在后台收藏文章、自己进化，看着数字蹭蹭往上涨……
- 这就好比请了个特别勤快的书童，天天替你买书、抄书、分门别类码上书架……（❌ 百字长比喻抢戏）
+ AI 已经能让知识库，收藏文章、自己打标签、自己进化，那是 AI 干的事儿，我们人呢？（✅ 一句短反问封喉）
```

### 2. 真实语料库回测账单（[backtest_corpus.py](scripts/backtest_corpus.py) 实跑可复现）

对仓库内 **[2 篇原声母本](references/asset-card.md) + [7 篇真实定稿](drafts/)（共 9 篇）** 与 **[4 份反面回归坏稿](tests/fixtures/)** 执行确定性回放：

```text
=== [1/2] 金标真稿零误伤回放（期望 100% PASS）===
  ✅ PASS | mother-01-聊模仿游戏                      | 585字 | 最长句 28字 | 题眼:「模仿游戏」
  ✅ PASS | mother-02-聊守规则                       | 632字 | 最长句 19字 | 题眼:「守规则」
  ✅ PASS | 2026-11-24-目标决定了高度.md                | 980字 | 最长句 21字 | 题眼:「目标与底线」
  ✅ PASS | 2026-11-24-看得懂的知识库.md                | 762字 | 最长句 18字 | 题眼:「看得懂的知识库」
  ✅ PASS | 2026-11-25-为什么举报没效果.md               | 745字 | 最长句 21字 | 题眼:「举报无力」
  ✅ PASS | 2026-11-25-字幕的重要性.md                 | 722字 | 最长句 24字 | 题眼:「字幕这件小事」
  ✅ PASS | 2026-11-25-改变的本质在改习惯.md              | 507字 | 最长句 21字 | 题眼:「改变的本质」
  ✅ PASS | 2026-11-25-知识诅咒的含金量还在提升.md           | 827字 | 最长句 21字 | 题眼:「沟通的层级」
  ✅ PASS | 2026-11-25-逆袭爽感与阶级跨越的幻觉.md           | 566字 | 最长句 22字 | 题眼:「爽剧的幻觉」

=== [2/2] 真实历史未改坏初稿拦截回放（期望 100% 拦截）===
  🛡️ INTERCEPTED (5处) | bad-01-看得懂的知识库-未改初稿.md -> LITERAL_BLACKLIST:琢磨了一下, LITERAL_BLACKLIST:懒病, LITERAL_BLACKLIST:蹭蹭往上涨, LITERAL_BLACKLIST:记过一桩传闻, LITERAL_BLACKLIST:把表达的底子说透了
  🛡️ INTERCEPTED (4处) | bad-02-为什么举报没效果-问句题眼初稿.md -> LITERAL_BLACKLIST:再往深走一层, LITERAL_BLACKLIST:非常常见, SIGNATURE_GREETING:为什么举报没效果, SIGNATURE_GREETING:为什么举报没效果
  🛡️ INTERCEPTED (1处) | bad-03-知识诅咒-含接不住初稿.md -> LITERAL_BLACKLIST:接不住
  🛡️ INTERCEPTED (11处) | bad-04-结构套话与长句排版泄漏.md -> LITERAL_BLACKLIST:三个维度, REGEX_PATTERN:今天我将从三个维度, REGEX_PATTERN:：极简、丝滑、高效。, REGEX_PATTERN:（准备阶段）, REGEX_PATTERN:模型/Agent要配好, SLOT_REPEAT:—— (×2), SLOT_REPEAT:最关键的是 (×3), BREATH_LENGTH:65汉字长句, VISUAL_MARKDOWN_LEAK:### 第一部分：开场, VISUAL_MARKDOWN_LEAK:**最关键的是**, SIGNATURE_GREETING:缺少固定开场白

--- 回测总账 ---
金标真稿通过率: 9/9 (误伤 0) | 历史坏稿拦截率: 4/4 (漏检 0)
```

---

## 快速开始

**前置条件**：仅需系统自带 `Python 3.8+`（零第三方依赖、零 API Key）。

```bash
# 通用 Agent Skills 一行安装
npx skills add chitu-tang/oral-script-writer

# 或按你使用的 Agent 手动克隆至全局技能目录：
# Antigravity : git clone https://github.com/chitu-tang/oral-script-writer.git ~/.gemini/config/skills/oral-script-writer
# Claude Code : git clone https://github.com/chitu-tang/oral-script-writer.git ~/.claude/skills/oral-script-writer
# Codex       : git clone https://github.com/chitu-tang/oral-script-writer.git ~/.codex/skills/oral-script-writer
```

> **切换为你自己的人设（可选）**：仓库默认内置「有知识文化、侃侃而谈的隔壁桌邻居」原声档案（[asset-card.md](references/asset-card.md)）。如需换成你自己的口吻，将空白模板 [asset-card.template.md](references/asset-card.template.md) 复制覆盖为 `references/asset-card.md` 并贴入 1 篇你自己的代表作即可。

装完直接对 Agent 说第一句话：

```text
写一期口播稿。主题：为什么越忙的人越没时间思考。粗想法：忙小事有即时反馈让人上瘾，深度思考反而痛苦，得给自己留空白时间。
```

---

## 触发方式

- `写一期口播稿，主题是……，大纲是 1… 2… 3…`（**P 标准 5 步管线**，带两次 `✋` 拍板）
- `继续下一篇。主题：……`（自动查 [history.md](history.md) 防撞题与钩子雷同）
- `这是我的详细踩坑笔记，按口播管线帮我核查并出大纲：……`（**Q 足料快进模式**，免追问直出大纲）
- `这个话题先帮我出个口播大纲和 3 个前 3 秒钩子`（**B 仅大纲模式**）
- `直接写一篇口播稿，不用停下来问我：……`（**A 直出模式**，内部仍强制跑通代码门禁）
- `「XXX」是我认为的 AI 词汇，加进黑名单`（实时写入 [ai-blacklist.txt](references/ai-blacklist.txt) 永久拉黑）

---

## 它会交付什么

| 管线阶段 | 可见交付物 | 作用 |
|---|---|---|
| **Step 1｜苏格拉底挖料** | 4–5 问《苏格拉底追问单》 | 逼出亲身观察、情绪现场与短题眼，杜绝空泛说教 |
| **Step 2 & 3｜核查与定纲 `✋`** | 《事实核查表》+《口播定稿大纲》（含 3 个钩子备选） | 拦截伪名言/错年份，拍板方向后再动笔，防白写千字 |
| **Step 4 & 5｜扩写与门禁 `✋`** | **【纯净提词器版】** + **【气口与重音演绎版】** + **【机械校验简报】** | 一份零符号直接粘进提词器，一份标好 `｜`、`【停顿】`、`【重音】` 找语感 |
| **定稿飞轮归档** | `drafts/*.md` + [history.md](history.md) 台账更新 | 防近期撞题、持续增厚个人案例池与专属黑名单 |

---

## 它和同类有什么不同

| 维度 | 常见短视频脚本 Skill | 通用去 AI 味 Skill（如 Humanizer） | `oral-script-writer`（本仓库） |
|---|---|---|---|
| **素材来源** | 容易一步直出、替作者编造经历 | 针对已有初稿做后期改写 | **先苏格拉底追问掏真事 + 联网核实外部出处**，严禁编造经历 |
| **口播听感约束** | 常混入书面括号、斜杠、小标题与超长句 | 聚焦书面阅读自然度 | **耳朵优先**：零视觉符号、单句硬红线 ≤ 32 汉字、双版本交付 |
| **规则执行力** | 纯靠 Prompt 软叮嘱，模型偶尔遗忘 | 纯靠 Prompt 清单自查 | **7 道 Python 确定性代码门禁**（字面+正则+复读+句长+题眼语法锁） |
| **越用越顺手** | 每次对话从零开始 | 静态通用规则 | **本地飞轮**：每删一个别扭词入黑名单、每定一篇稿进回测集 |

---

## 安全边界

- **绝不编造个人经历**：你没说过的亲身故事，Agent 绝不脑补代笔。
- **两道人工铁闸不跳步**：默认模式下，Step 3 定大纲后与 Step 5 终稿后必须停下等你确认。
- **不静默带病交付**：未通过 `scripts/ai_tone_guard.py` 退出码 `0` 校验的文稿禁止端上桌面；若你主动要求保留某个黑名单词，会显式列出请示豁免。
- **本地数据零外泄**：所有草稿、台账与个人资产卡均以纯文本 Markdown 存储在本地仓库内，脚本无任何外部网络请求，绝不自动删除 `drafts/` 历史稿件。

---

## 文件结构

```text
oral-script-writer/
├── SKILL.md                           # 主控管线指令（四模式路由、5步SOP、失败降级与安全边界）
├── PIPELINE_CANVAS.md                 # 管线设计画布（4张设计表 + 5步 AOP 规范）
├── history.md                         # 已发口播选题与钩子去重台账
├── test-prompts.json                  # 4 类标准路由与负触发边界测试 Prompt
├── references/                        # 本地写作规则库（Local Harness）
│   ├── asset-card.md                  # 当前激活的个人素材资产卡与原声母本
│   ├── asset-card.template.md         # 空白资产卡模板（新用户 3 分钟切换人设）
│   ├── style-guide.md                 # 口播语感规范（含三次实战亲改提炼的 11 条细则）
│   ├── ai-blacklist.txt               # 10 类黑名单库（字面词 + regex + regex_max1 + repeatN）
│   ├── review-rubric.md               # 五步红队审稿标准与终极四问
│   └── output-templates.md            # 各步骤写死的 O 层输出模板
├── scripts/
│   ├── ai_tone_guard.py               # 7 道确定性代码门禁（零外部依赖 CLI）
│   ├── backtest_corpus.py             # 金标真稿 vs 历史坏初稿全量回测器
│   ├── archive_episode.py             # 定稿门禁复核与 history.md 自动归档工具
│   └── test_ai_tone_guard.py          # 拦截器单元测试
├── examples/                          # 真实端到端与改稿对照标杆（gold-01 ~ gold-03）
├── tests/fixtures/                    # 反面回归测试样本（bad-01 ~ bad-04，覆盖全部 7 道门禁）
├── docs/evaluation.md                 # 维护者回归测试协议与人工五维评分尺
└── drafts/                            # 已定稿口播逐字稿归档库
```

---

## 验证与测试

克隆后在仓库根目录运行以下两条命令，1 秒内验证全部门禁与历史语料回放：

```bash
# 运行拦截器单元测试（5 组测试）
python3 -m unittest discover -s scripts -p 'test_*.py' -v

# 运行 9 篇真稿 + 4 份反面坏稿回放对账（期望：误伤 0，漏检 0）
python3 scripts/backtest_corpus.py
```

---

## 致谢

- 本地写作 Harness 与黑名单飞轮思路启发自空格的键盘（[SpaceZephyr/build-your-harness](https://github.com/SpaceZephyr/build-your-harness)）
- 管线 4 张表与 AOP 结构参考自「通用管线设计画布（洋洋）」
- 去 AI 味分层视角与中文套话分类参考自 [alchaincyf/tramstop-skill](https://github.com/alchaincyf/tramstop-skill) 与 [op7418/Humanizer-zh](https://github.com/op7418/Humanizer-zh)
- v2.0 结构体检、活体回测与仓库规范经 [LearnPrompt/luban-skill](https://github.com/LearnPrompt/luban-skill)（鲁班工坊）打磨

## License

[MIT](LICENSE)
