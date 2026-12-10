import copy
import json
import unittest
from pathlib import Path

from test_builder import ROOT, builder, render


def modern_sample():
    data = json.loads((ROOT / "examples/modern-tabs-matrix.json").read_text(encoding="utf-8"))
    data["sections"][1]["folds"][0]["figure"]["src"] = str(ROOT / "examples/assets/architecture.svg")
    return data


class ModernTabsTests(unittest.TestCase):
    def test_default_reading_mode_is_tabs_and_example_passes_strict(self):
        data = {
            "title": "默认多 Tab 检验",
            "generatedAt": "2026-12-10",
            "verdict": {"label": "通过校验", "summary": "用于检查默认模式与最小结构。"},
            "findings": [],
            "evidence": [],
        }
        output = render(data)
        self.assertIn('data-reading-mode="tabs"', output)
        self.assertIn('role="tablist"', output)
        self.assertNotIn('id="report-outline"', output)
        self.assertNotIn('id="metrics"', output)

        showcase = modern_sample()
        self.assertEqual(builder.unknown_fields(showcase), [])
        self.assertEqual(builder.diagram_unknown_fields(showcase), [])
        self.assertEqual(builder.modern_unknown_fields(showcase), [])
        self.assertEqual(builder.readability_warnings(showcase), [])
        out = render(showcase)
        self.assertIn('data-theme="dark"', out)
        self.assertIn('class="matrix"', out)
        self.assertIn('id="detail-drawer"', out)
        self.assertIn('id="detail-popover"', out)
        self.assertIn('id="details-inventory"', out)

    def test_matrix_alignment_and_stage_specific_overrides(self):
        out = render(modern_sample())
        self.assertIn('GW-01 统一身份鉴权（多密钥轮转）', out)
        self.assertIn('data-detail="cap-auth-s2"', out)
        self.assertIn('class="cap-pill state-planned"', out)
        self.assertIn('class="print-state">[后置预留]</span>', out)

    def test_details_inventory_supports_noscript_and_escapes_html(self):
        data = modern_sample()
        data["details"][0]["title"] = '<script>xss()</script>'
        data["details"][0]["rows"][0]["value"] = '<img src=x onerror=alert(1)>'
        out = render(data)
        self.assertNotIn('<script>xss()', out)
        self.assertNotIn('<img src=x', out)
        self.assertIn('&lt;script&gt;xss()', out)
        self.assertIn('href="#detail-entry-1"', out)
        self.assertIn('id="detail-entry-1"', out)

    def test_validation_rejects_invalid_theme_matrix_and_dangling_details(self):
        bad = modern_sample()
        bad["theme"] = "neon"
        with self.assertRaisesRegex(ValueError, "theme"):
            builder.validate(bad)

        bad = modern_sample()
        bad["sections"][0]["groups"][0]["items"][0]["states"] = {"absent-col": "new"}
        with self.assertRaisesRegex(ValueError, "未定义的列"):
            builder.validate(bad)

        bad = modern_sample()
        bad["sections"][0]["groups"][0]["items"][0]["detailId"] = "no-such-detail"
        with self.assertRaisesRegex(ValueError, "detailId"):
            builder.validate(bad)

        bad = modern_sample()
        bad["metrics"][0]["detailId"] = "no-such-detail"
        with self.assertRaisesRegex(ValueError, "detailId"):
            builder.validate(bad)

        bad = modern_sample()
        bad["diagrams"][0]["nodes"][0]["detailId"] = "no-such-detail"
        with self.assertRaisesRegex(ValueError, "detailId"):
            builder.validate(bad)

        bad = modern_sample()
        bad["sections"][1]["columns"] = 4
        with self.assertRaisesRegex(ValueError, "columns"):
            builder.validate(bad)

    def test_modern_unknown_fields_catches_typos(self):
        data = modern_sample()
        data["sections"][0]["groups"][0]["items"][0]["typoField"] = "oops"
        data["details"][0]["extraHint"] = "oops"
        warnings = builder.modern_unknown_fields(data)
        self.assertTrue(any("typoField" in w for w in warnings))
        self.assertTrue(any("extraHint" in w for w in warnings))

    def test_style_readability_warnings_flag_long_prose_and_fillers_nonblocking(self):
        data = {
            "title": "可读性提醒检验",
            "generatedAt": "2026-12-10",
            "verdict": {"label": "需精简", "summary": "综上所述，下面我们来全面深入看这个结论的具体的系统的完整的实施方案和全部细节，这是为了测试超长结论段落是否会被正确识别并给出温和提醒。" * 3},
            "findings": [],
            "evidence": [],
            "sections": [
                {
                    "id": "s1",
                    "title": "正文",
                    "kind": "cards",
                    "items": [
                        {
                            "title": "冗长卡",
                            "body": "这是一个层层的冗余的复杂的难以一口气读完的超长说明的句子，用来测试连续四个以上的的字结构以及超过五十五字的长句是否触发了非阻塞式提醒，并进行优化处理。"
                        }
                    ],
                }
            ],
        }
        warnings = builder.readability_warnings(data)
        joined = "\n".join(warnings)
        self.assertIn("核心结论摘要超过", joined)
        self.assertIn("的」字连用", joined)
        self.assertIn("模板化或空转用语", joined)
        self.assertIn("可读性提醒检验", render(data))

    def test_all_examples_build_cleanly(self):
        for path in sorted((ROOT / "examples").glob("*.json")):
            with self.subTest(example=path.name):
                data = json.loads(path.read_text(encoding="utf-8"))
                builder.validate(data)
                out = builder.Renderer(data, path.parent).render()
                self.assertIn(data["title"], out)


if __name__ == "__main__":
    unittest.main()
