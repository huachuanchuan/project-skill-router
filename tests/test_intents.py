"""Live integration checks. Run from the target project using Python 3.10+."""
import json
from pathlib import Path
import subprocess
import sys
import unittest


ROUTER = Path(__file__).resolve().parents[1] / "scripts" / "route.py"
TARGETS = {"insightpro", "idea-discovery", "novelty-check", "fast-anything",
           "fast-optimize", "fast-resources", "fast-verify"}


def route(task):
    command = [sys.executable, "-B", str(ROUTER), "--task", task,
               "--project", str(Path.cwd()), "--top", "12", "--json"]
    if ".gemini" in ROUTER.parts:
        for root in ("skills", "plugins"):
            command.extend(["--catalog-root", str(Path.home() / ".gemini/config" / root)])
    data = json.loads(subprocess.check_output(command))
    names = [item["name"] for item in data["candidates"]]
    print(task, "=>", ", ".join(names[:3]), flush=True)
    return names


class Routing(unittest.TestCase):
    def check_cases(self, cases):
        for task, primary, secondary in cases:
            with self.subTest(task=task):
                names = route(task)
                self.assertIn(primary, names[:3])
                if secondary:
                    self.assertIn(secondary, names[:5])

    def test_research(self):
        self.check_cases([
            ("分析有限元与深度学习结合的研究空白，提出具有可行性的创新方向，并追溯原始论文", "insightpro", "idea-discovery"),
            ("帮我挖掘科研选题和创新点", "insightpro", "idea-discovery"),
            ("帮我找科研选题，挖掘研究空白并查新", "insightpro", "novelty-check"),
            ("做一次文献查新，判断有没有人做过这个课题", "novelty-check", "insightpro"),
            ("请对论文做创新性验证", "novelty-check", "insightpro"),
            ("Find research gaps in neural operators", "insightpro", "idea-discovery"),
        ])

    def test_performance(self):
        self.check_cases([
            ("帮我分析这个Python程序的性能瓶颈，降低内存占用并优化运行速度", "fast-anything", "fast-resources"),
            ("这段代码跑得太慢，帮我看看时间都花在哪了", "fast-anything", None),
            ("帮我给程序加速，优化运行速度", "fast-optimize", "fast-anything"),
            ("服务疑似内存泄漏，CPU占用也很高", "fast-resources", None),
            ("做性能回归测试，比较修改前后的耗时", "fast-verify", None),
            ("Check for a memory leak in this service", "fast-resources", None),
        ])

    def test_fresh_phrasings(self):
        self.check_cases([
            ("机器学习辅助拓扑优化还有哪些研究缺口值得投入？", "insightpro", "idea-discovery"),
            ("想给毕业论文找几个有价值的创新点", "insightpro", "idea-discovery"),
            ("判断这个降阶模型的新颖性，帮我看看相关文献", "novelty-check", "insightpro"),
            ("我的求解脚本执行特别慢，主要卡在哪里？", "fast-anything", None),
            ("这段仿真代码怎么提速？", "fast-optimize", "fast-anything"),
            ("后台进程的内存持续增长，请帮忙排查", "fast-resources", None),
            ("这个服务的 CPU 使用率一直超过90%，查一下原因", "fast-resources", None),
            ("重构后导出速度变慢了，比较一下两个版本", "fast-verify", None),
        ])

    def test_other_tasks(self):
        for task in ("润色这篇论文的摘要，保持原意", "优化网页布局和按钮间距",
                     "分析复合材料的力学性能", "写一个线性回归模型", "推荐一条高速内存条"):
            with self.subTest(task=task):
                self.assertFalse(TARGETS.intersection(route(task)[:3]))

    def test_conversational(self):
        self.check_cases([
            ("这个领域还有哪些值得做的课题？", "insightpro", "idea-discovery"),
            ("这个想法之前有没有人研究过？", "novelty-check", "insightpro"),
            ("帮我看看这个程序为什么跑得这么慢", "fast-anything", None),
            ("进程的内存一直在涨，帮我查一下", "fast-resources", None),
            ("这次改完比之前还慢，帮我对比下", "fast-verify", None),
        ])

    def test_near_misses(self):
        for task in ("检查新建的文档是否有错别字", "检查新版本的网页布局", "专利查新", "帮我检查新闻稿的语法"):
            with self.subTest(task=task):
                self.assertFalse({"novelty-check", "insightpro"}.intersection(route(task)[:3]))

    def test_explicit(self):
        for task, expected in [("Fast Anything 优化这个程序", "fast-anything"),
                               ("使用 InsightPro 分析研究空白", "insightpro")]:
            with self.subTest(task=task):
                self.assertEqual(route(task)[0], expected)


if __name__ == "__main__":
    unittest.main()
