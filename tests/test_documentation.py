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
        self.assertEqual(en, ["Research question", "Main findings", "Quick start", "Reproduction routes",
                              "Repository layout", "Data", "Citation", "License"])
        self.assertEqual(zh, ["研究问题", "主要发现", "快速开始", "复现路径", "仓库目录", "数据", "引用", "许可"])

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
