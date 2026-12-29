from collections import Counter
from pathlib import Path
import re
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]


class DocumentationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.en = (ROOT / "README.md").read_text(encoding="utf-8")
        cls.zh = (ROOT / "README.zh-CN.md").read_text(encoding="utf-8")

    def test_parallel_section_structure(self):
        en = re.findall(r"^## (.+)$", self.en, re.M)
        zh = re.findall(r"^## (.+)$", self.zh, re.M)
        self.assertEqual(en, [
            "Overview", "Main findings", "Getting started", "Figures and analyses",
            "Reproduction scope", "Repository structure", "Data availability",
            "Citation", "License", "Contact",
        ])
        self.assertEqual(zh, [
            "研究概述", "主要发现", "快速上手", "图表与分析", "复现范围",
            "仓库结构", "数据获取", "引用", "许可", "联系与反馈",
        ])

    def test_identical_commands(self):
        self.assertEqual(re.findall(r"```bash\n(.*?)```", self.en, re.S),
                         re.findall(r"```bash\n(.*?)```", self.zh, re.S))

    def test_parallel_numeric_details(self):
        en = re.split(r"^## .+$", self.en, flags=re.M)
        zh = re.split(r"^## .+$", self.zh, flags=re.M)
        for i, (a, b) in enumerate(zip(en, zh)):
            self.assertEqual(Counter(re.findall(r"\d+(?:[.,]\d+)*", a)),
                             Counter(re.findall(r"\d+(?:[.,]\d+)*", b)), f"Section {i}")

    def test_same_repository_paths(self):
        self.assertEqual(re.findall(r"\| `([^`]+/)` \|", self.en),
                         re.findall(r"\| `([^`]+/)` \|", self.zh))

    def test_paper_citation_and_publication_reservation(self):
        citation = yaml.safe_load((ROOT / "CITATION.cff").read_text())
        for text in [self.en, self.zh]:
            self.assertIn(citation["title"], text)
            self.assertIn("CITATION.cff", text)
            self.assertIn("DOI", text)
            self.assertIn("v" + str(citation["version"]), text)
            for author in citation["authors"]:
                self.assertIn(author["given-names"] + " " + author["family-names"], text)
        self.assertNotIn("doi", citation)
        self.assertNotIn("preferred-citation", citation)


if __name__ == "__main__":
    unittest.main()
