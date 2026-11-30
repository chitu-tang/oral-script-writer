import pathlib
import sys
import unittest

SCRIPTS_DIR = pathlib.Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from ai_tone_guard import audit_text

REPO_ROOT = SCRIPTS_DIR.parent
BLACKLIST_PATH = REPO_ROOT / "references" / "ai-blacklist.txt"

USER_SAMPLE_1 = """我明明就是模仿某某人写作的风格写的，怎么就感觉不对味呢？

你好，朋友。今天我们来聊模仿游戏。

原来模仿某个人的写作风格，还得分析内容架构、拆解用词方式、摸索行文节奏。抓耳挠腮弄个半天，才理解，作者是这样构思的。

现在有 AI 了以后，做这件事太简单了，把要模仿的稿子丢给AI，分分钟把范本捋得清清楚楚，你让它帮你仿写一篇，ok，没问题，也是分分钟把稿件弄出来。那是不是代表我们已经能用很简单的方式去模仿别人写作了？

当然不行，不管 AI 怎么学习，要么结构像了，但里面的内容达不到那种意境；要么是内容有了，其中的文字过于规整。这就好比用预制菜来代替刚从猛火热油的锅里盛出来的鱼香肉丝，那股烟火气是预制菜怎么也替代不了的。

难道只有不用 AI，我们亲手去模仿才能拿到范本的那种风格吗？对不起，还是不行。因为一个人的风格不只是眼前的这篇文章，更是他的经历、习惯、脾气，是他喝过的每一杯咖啡、谈过的每一段恋爱、走过的每一程风景，换句话说，也就是风格是文字的灵魂。

我们每个人都是独立的个体，怎么可能模仿得了别人的灵魂？写得再像，不对味也正常。

那这样看来，是不是模仿就没有了意义？有意义，我们模仿的是对文字的感觉。

模仿之后，再把自己最舒服的书写方式放入进去。这样我们的风格才能慢慢成型。

村上春树写《且听风吟》开篇，也有模仿，他要模仿英文的写作方式，于是，他搬出英文打字机，即便英语不够用，词和句法都有限，他还是坚持往下写，写完，再移植回日语，出来一种新文体，他说那是他自己独特的文体。你看，这才是模仿的意义所在。

学像了不算本事。学像了还能有自己的灵魂在里面，才算。"""

USER_SAMPLE_2 = """在新闻上看到，某小区，有好几辆车套别人业主车牌进出停车场逃费。随手点开评论区，我以为大家会说套牌不对，结果，一大半是在教怎么逃费的，还有在骂停车费太贵的。

你好，朋友。今天我们来聊守规则。

不管是教人逃费，还是骂收费太贵，其实背后说的是同一件事，对规则的不满。这问题就来了，当规则对我不利的时候，还守不守。

我是这样看的，

要是觉得停车费贵、收费不合理，完全可以明着拒缴，顶多就是个民事纠纷。我可以举证停车场违规、服务不达标，可以跟物业对簿公堂，好，哪怕我的理站不住，最坏的结果不过是依法补缴，个人始终是干干净净的，没有违法记录。

但是，一旦挂上假牌偷偷溜进溜出，这个性质立刻变了。

伪造号牌的后果是什么？是罚款、记 12 分，情节重的，拘留，有的地方会按诈骗论处。哪怕解释说，那个拍照只是为了逃费使用，我不会用来上路的，对不起，对于号牌的相关规定，那是交规里有明确要求的，不是我们说什么就是什么。

可能有人会说，哪有那么严格啊。这个不是我自己瞎编啊，之前看到过类似新闻，也是用伪造号牌逃费一千八百三十块，然后就是五千罚款、12 分和拘留。

咱们嫌饭馆的菜贵。可以拍桌子理论、当场拒付，是争执；如果变成吃完抹嘴、偷偷溜单，那就是吃霸王餐了。同样是对收费不满的态度，一个在规则里博弈，一个把自己送到了规则对面。你猜警察来了会处理哪个。

评论区那些支招的人，没人知道他们是不是真在这么干，起码在评论区，他们只是借别人的违法，完成一次自己的情绪发泄，零成本，零责任。

这里面还有真正危险的东西——他们传播的观念：规则可以按性价比决定守不守。这个观念今天用在停车杆上，明天就会用在更大的地方。人对规则的每一次绕行，都在重新定义自己是哪种人。

好，今天我们就聊到这里，明天见。"""


class TestAiToneGuard(unittest.TestCase):
    def test_user_authentic_voice_samples_pass(self) -> None:
        r1 = audit_text(USER_SAMPLE_1, BLACKLIST_PATH, min_hanzi=500, max_hanzi=1100)
        self.assertTrue(r1.passed, msg=f"Sample 1 failed ({r1.hanzi_count} hanzi): {r1.violations}")
        r2 = audit_text(USER_SAMPLE_2, BLACKLIST_PATH, min_hanzi=500, max_hanzi=1100)
        self.assertTrue(r2.passed, msg=f"Sample 2 failed ({r2.hanzi_count} hanzi): {r2.violations}")

    def test_catches_literal_regex_repeat_and_punct(self) -> None:
        slop = (
            "<!-- SPOKEN_START -->\n"
            "在当今数字化时代——AI写作——已经直接封神。"
            "很多人以为提示词不重要，其实背后的底层逻辑是不是工具不行，而是思维没跟上。"
            "这不是表面现象，而是深层变革。"
            "今天我将从三个维度拆解：极简、丝滑、高效。"
            "最关键的是第一步（也就是准备阶段），模型/Agent要配好。"
            "最关键的是第二步，最关键的是第三步。希望对大家有帮助！\n"
            "<!-- SPOKEN_END -->"
        )
        report = audit_text(slop, BLACKLIST_PATH, min_hanzi=0, max_hanzi=0)
        self.assertFalse(report.passed)
        gates = {v.gate for v in report.violations}
        self.assertIn("LITERAL_BLACKLIST", gates)
        self.assertIn("REGEX_PATTERN", gates)
        self.assertIn("SLOT_REPEAT", gates)

        matched_items = " | ".join(v.matched for v in report.violations)
        self.assertIn("—— (×2)", matched_items)
        self.assertIn("在当今数字化时代", matched_items)
        self.assertIn("直接封神", matched_items)
        self.assertIn("最关键的是 (×3)", matched_items)

    def test_catches_breathless_long_clause_and_markdown_leak(self) -> None:
        bad_spoken = (
            "<!-- SPOKEN_START -->\n"
            "### 第一部分\n"
            "**重点来了**，如果你在写口播稿的时候把三十五个字以上超长定语全部塞进同一个没有逗号的句子里一口气念完就会当场憋过气去。\n"
            "<!-- SPOKEN_END -->"
        )
        report = audit_text(bad_spoken, BLACKLIST_PATH, min_hanzi=0, max_hanzi=0)
        self.assertFalse(report.passed)
        gates = {v.gate for v in report.violations}
        self.assertIn("BREATH_LENGTH", gates)
        self.assertIn("VISUAL_MARKDOWN_LEAK", gates)

    def test_gold_example_passes_zero_violations(self) -> None:
        for fname in (
            "gold-01-目标决定了高度-端到端标杆.md",
            "gold-02-看得懂的知识库-用户改定对照标杆.md",
            "gold-03-举报无力-微调精修标杆.md",
        ):
            gold_path = REPO_ROOT / "examples" / fname
            report = audit_text(gold_path.read_text(encoding="utf-8"), BLACKLIST_PATH)
            self.assertTrue(report.passed, msg=f"{fname} failed: {report.violations}")
            self.assertLessEqual(report.max_clause_hanzi, 32)

    def test_signature_greeting_catches_question_topic_and_first_para(self) -> None:
        question_topic = (
            "<!-- SPOKEN_START -->\n"
            "前两天，我举报了别人。\n\n"
            "你好，朋友。今天我们来聊为什么举报没效果。\n\n"
            "事情是这样的。\n"
            "<!-- SPOKEN_END -->"
        )
        rep1 = audit_text(question_topic, BLACKLIST_PATH, min_hanzi=0, max_hanzi=0)
        self.assertFalse(rep1.passed)
        gates1 = {v.gate for v in rep1.violations}
        self.assertIn("SIGNATURE_GREETING", gates1)

        # Custom profile can opt out cleanly via signature_check=False
        rep_optout = audit_text(
            "<!-- SPOKEN_START -->\n今天直接聊点实在的。\n<!-- SPOKEN_END -->",
            BLACKLIST_PATH,
            min_hanzi=0,
            max_hanzi=0,
            signature_check=False,
        )
        self.assertTrue(rep_optout.passed)


if __name__ == "__main__":
    unittest.main()
