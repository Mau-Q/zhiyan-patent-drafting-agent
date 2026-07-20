from __future__ import annotations

import copy
import unittest

from patent_agent.adapters.fake import FakeModelAdapter
from patent_agent.claim_workflow import (
    PARTIAL_SEARCH_LIMITATION,
    normalize_claim_plan,
    normalize_claims,
    normalize_difference_analysis,
    render_claims_markdown,
    validate_claims,
)
from patent_agent.errors import ParseError


def fake_result(task: str) -> dict:
    return FakeModelAdapter().complete_json(
        system_prompt="fixture",
        user_prompt=f"TASK:{task}\n",
    ).data


def prior_records() -> list[dict]:
    return [
        {
            "publication_number": "FIXTURE-CN-0001",
            "title": "分层缓存对象迁移方法（测试 Fixture）",
        },
        {
            "publication_number": "FIXTURE-CN-0002",
            "title": "缓存热度预测方法（测试 Fixture）",
        },
    ]


def normalized_payloads() -> tuple[dict, dict, dict]:
    difference = normalize_difference_analysis(
        fake_result("DIFFERENCE_ANALYSIS"),
        selected_patent_point_id="PP-001",
        search_mode="fake",
        prior_art_records=prior_records(),
    )
    plan = normalize_claim_plan(
        fake_result("CLAIM_PLAN"),
        search_mode="fake",
        difference_analysis=difference,
    )
    claims = normalize_claims(fake_result("CLAIM_DRAFTING"), search_mode="fake")
    return difference, plan, claims


class ClaimWorkflowTests(unittest.TestCase):
    def test_partial_search_status_and_limitation_flow_through_claim_artifacts(self):
        partial_with_records = normalize_difference_analysis(
            fake_result("DIFFERENCE_ANALYSIS"),
            selected_patent_point_id="PP-001",
            search_mode="real_cnipa",
            prior_art_records=prior_records(),
            search_status="partial_with_records",
        )
        self.assertEqual(
            partial_with_records["analysis_scope"]["search_status"],
            "partial_with_records",
        )
        self.assertIn(PARTIAL_SEARCH_LIMITATION, partial_with_records["limitations"])
        partial_fixture = normalize_difference_analysis(
            fake_result("DIFFERENCE_ANALYSIS"),
            selected_patent_point_id="PP-001",
            search_mode="fixture_after_transport_error",
            prior_art_records=prior_records(),
            search_status="partial_no_records",
        )
        self.assertIn(PARTIAL_SEARCH_LIMITATION, partial_fixture["limitations"])
        self.assertTrue(any("Fixture 演示数据" in item for item in partial_fixture["limitations"]))

        raw = fake_result("DIFFERENCE_ANALYSIS")
        partial_no_records = normalize_difference_analysis(
            raw,
            selected_patent_point_id="PP-002",
            search_mode="real_cnipa",
            prior_art_records=[],
            search_status="partial_no_records",
        )
        self.assertEqual(
            partial_no_records["analysis_status"],
            "search_incomplete_no_comparable_prior_art",
        )
        self.assertEqual(partial_no_records["comparisons"], [])
        self.assertEqual(partial_no_records["candidate_distinguishing_features"], [])
        self.assertTrue(partial_no_records["claim_drafting_candidates"])

        plan = normalize_claim_plan(
            fake_result("CLAIM_PLAN"),
            search_mode="real_cnipa",
            difference_analysis=partial_no_records,
        )
        claims = normalize_claims(
            fake_result("CLAIM_DRAFTING"),
            search_mode="real_cnipa",
            search_status="partial_no_records",
            search_limitation=PARTIAL_SEARCH_LIMITATION,
        )
        report = validate_claims(
            claims,
            plan,
            source_materials="材料包含双时间窗、写入预算、冷却状态、版本核验、摘要核验和失败回退。",
        )
        markdown = render_claims_markdown(claims, plan["title"])
        self.assertIn(PARTIAL_SEARCH_LIMITATION, plan["warnings"])
        self.assertEqual(
            plan["artifact_metadata"]["search_status"],
            "partial_no_records",
        )
        self.assertEqual(
            claims["artifact_metadata"]["search_status"],
            "partial_no_records",
        )
        self.assertEqual(
            report["artifact_metadata"]["search_status"],
            "partial_no_records",
        )
        self.assertIn(PARTIAL_SEARCH_LIMITATION, markdown)
        self.assertNotIn("partial_no_records", "\n".join(row["text"] for row in claims["claims"]))

    def test_difference_analysis_marks_fixture_and_filters_unknown_publication(self):
        raw = fake_result("DIFFERENCE_ANALYSIS")
        unknown = copy.deepcopy(raw["comparisons"][0])
        unknown["publication_number"] = "CN999999999A"
        raw["comparisons"].append(unknown)
        raw["comparisons"][0]["prior_art_title"] = "模型编造标题"
        normalized = normalize_difference_analysis(
            raw,
            selected_patent_point_id="PP-001",
            search_mode="fixture_after_zero_results",
            prior_art_records=prior_records(),
        )
        self.assertTrue(normalized["analysis_scope"]["fixture_based"])
        self.assertIn("仅用于演示 Agent 流程", normalized["analysis_scope"]["notice"])
        self.assertNotIn("CN999999999A", {row["publication_number"] for row in normalized["comparisons"]})
        self.assertTrue(any("CN999999999A" in item for item in normalized["limitations"]))
        self.assertTrue(all(row["feature_id"].startswith("TF-") for row in normalized["target_features"]))
        self.assertEqual(normalized["comparisons"][0]["prior_art_title"], "缓存热度预测方法（测试 Fixture）")

    def test_difference_analysis_rejects_negative_legal_conclusion(self):
        raw = fake_result("DIFFERENCE_ANALYSIS")
        raw["comparisons"][0]["analysis"] = "因此具备新颖性并且必然授权。"
        with self.assertRaises(ParseError):
            normalize_difference_analysis(
                raw,
                selected_patent_point_id="PP-001",
                search_mode="real_cnipa",
                prior_art_records=prior_records(),
            )

    def test_difference_analysis_accepts_zero_result_placeholders_without_comparisons(self):
        raw = fake_result("DIFFERENCE_ANALYSIS")
        raw["comparisons"][0]["publication_number"] = ""
        raw["comparisons"][1]["publication_number"] = "CN999999999A"

        normalized = normalize_difference_analysis(
            raw,
            selected_patent_point_id="PP-002",
            search_mode="real_cnipa",
            prior_art_records=[],
        )

        self.assertEqual(normalized["comparisons"], [])
        self.assertEqual(normalized["analysis_status"], "no_comparable_prior_art")
        self.assertEqual(normalized["analysis_scope"]["comparable_record_count"], 0)
        self.assertFalse(normalized["analysis_scope"]["fixture_based"])
        self.assertTrue(normalized["target_features"])
        self.assertEqual(normalized["candidate_distinguishing_features"], [])
        self.assertEqual(
            len(normalized["claim_drafting_candidates"]),
            len(normalized["target_features"]),
        )
        self.assertIn("不能据此判断", normalized["analysis_scope"]["notice"])
        self.assertTrue(any("zero_results" in item for item in normalized["limitations"]))
        self.assertFalse(any("CN999999999A" in item for item in normalized["limitations"]))

        plan = normalize_claim_plan(
            fake_result("CLAIM_PLAN"),
            search_mode="real_cnipa",
            difference_analysis=normalized,
        )
        self.assertEqual(plan["artifact_metadata"]["analysis_status"], "no_comparable_prior_art")
        self.assertTrue(any("仅基于本方案" in item for item in plan["warnings"]))

        raw["target_features"][0]["source_summary"] = "现有技术未披露该特征。"
        with self.assertRaises(ParseError):
            normalize_difference_analysis(
                raw,
                selected_patent_point_id="PP-002",
                search_mode="real_cnipa",
                prior_art_records=[],
            )

    def test_claim_plan_carries_distinguishing_features_without_mechanical_types(self):
        difference, plan, _claims = normalized_payloads()
        distinguishing = {row["feature_id"] for row in difference["candidate_distinguishing_features"]}
        planned = {
            feature["feature_id"]
            for row in plan["independent_claims"]
            for feature in row["essential_features"]
        } | {
            feature["feature_id"]
            for row in plan["dependent_feature_groups"]
            for feature in row["features"]
        }
        self.assertTrue(distinguishing.issubset(planned))
        self.assertEqual(plan["recommended_claim_types"], ["method", "system"])
        self.assertNotIn("storage_medium", plan["recommended_claim_types"])
        bad_plan = fake_result("CLAIM_PLAN")
        bad_plan["warnings"] = ["该方案必然授权。"]
        with self.assertRaises(ParseError):
            normalize_claim_plan(
                bad_plan,
                search_mode="fake",
                difference_analysis=difference,
            )

    def test_claim_plan_normalizes_recommended_types_to_actual_independent_plan(self):
        difference, _plan, _claims = normalized_payloads()
        raw = fake_result("CLAIM_PLAN")
        raw["recommended_claim_types"] = ["method", "device"]
        raw["dependent_feature_groups"][0]["features"][0] = copy.deepcopy(
            raw["independent_claims"][0]["essential_features"][0]
        )

        normalized = normalize_claim_plan(
            raw,
            search_mode="real_cnipa",
            difference_analysis=difference,
        )

        self.assertEqual(
            normalized["recommended_claim_types"],
            ["method", "system"],
        )
        self.assertEqual(
            normalized["dependent_feature_groups"][0]["features"][0]["feature_id"],
            "TF-001",
        )
        self.assertEqual(
            normalized["artifact_metadata"]["normalizations"],
            [
                {
                    "rule": "recommended_types_match_independent_plan",
                    "removed": ["device"],
                    "added": ["system"],
                }
            ],
        )
        self.assertTrue(
            any("recommended_claim_types" in warning for warning in normalized["warnings"])
        )

    def test_claims_normalize_scalar_dependency_without_accepting_other_types(self):
        raw = fake_result("CLAIM_DRAFTING")
        raw["claims"][1]["depends_on"] = 1
        normalized = normalize_claims(raw, search_mode="real_cnipa")
        self.assertEqual(normalized["claims"][1]["depends_on"], [1])
        self.assertEqual(
            normalized["artifact_metadata"]["normalizations"],
            [{"rule": "scalar_dependency_to_list", "claim_number": 2}],
        )

        raw["claims"][1]["depends_on"] = "1"
        with self.assertRaises(ParseError):
            normalize_claims(raw, search_mode="real_cnipa")

    def test_dependent_without_new_high_level_feature_is_advisory(self):
        _difference, plan, claims = normalized_payloads()
        advisory = copy.deepcopy(claims["claims"][1])
        advisory.update(
            {
                "claim_id": "CL-007",
                "claim_number": 7,
                "depends_on": [1],
                "feature_ids": ["TF-001"],
                "text": "7. 根据权利要求1所述的方法，其中双时间窗采用预设长度。",
            }
        )
        claims["claims"].append(advisory)

        report = validate_claims(
            claims,
            plan,
            source_materials="材料包含双时间窗和预设窗口长度。",
        )

        self.assertTrue(report["passed"], report["issues"])
        self.assertIn(
            "dependent_adds_feature",
            {warning["rule"] for warning in report["warnings"]},
        )

    def test_claim_validation_accepts_method_and_system_draft(self):
        _difference, plan, claims = normalized_payloads()
        report = validate_claims(
            claims,
            plan,
            source_materials="材料包含双时间窗、写入预算、冷却状态、版本核验、摘要核验和失败回退。",
        )
        self.assertTrue(report["passed"], report["issues"])
        self.assertEqual(report["schema_version"], "claim_validation_v2")
        self.assertIn(
            report["professional_quality"]["status"],
            {"passed", "passed_with_advisories"},
        )
        self.assertFalse(
            report["professional_quality"]["automatic_legal_conclusion"]
        )
        self.assertEqual(len(claims["claims"]), 6)
        markdown = render_claims_markdown(claims, plan["title"])
        self.assertIn("AI 辅助生成的权利要求草案", markdown)
        self.assertIn("1. 一种分层缓存自适应迁移方法", markdown)
        self.assertNotIn("FIXTURE-CN-0001", markdown)
        without_text_number = copy.deepcopy(claims)
        without_text_number["claims"][0]["text"] = (
            without_text_number["claims"][0]["text"].split(". ", 1)[1]
        )
        legacy_compatible_report = validate_claims(
            without_text_number,
            plan,
            source_materials=(
                "材料包含双时间窗、写入预算、冷却状态、"
                "版本核验、摘要核验和失败回退。"
            ),
        )
        self.assertTrue(
            legacy_compatible_report["passed"],
            legacy_compatible_report["issues"],
        )
        rendered = render_claims_markdown(
            without_text_number,
            plan["title"],
        )
        self.assertIn("1. 一种分层缓存自适应迁移方法", rendered)

    def test_claim_validation_detects_required_deterministic_failures(self):
        _difference, plan, baseline = normalized_payloads()
        cases: list[tuple[str, dict, str]] = []

        bad = copy.deepcopy(baseline)
        bad["claims"][1]["text"] = bad["claims"][1]["text"].replace(
            "2.",
            "7.",
            1,
        )
        cases.append(
            ("text_number_metadata", bad, "text_number_matches_metadata")
        )

        bad = copy.deepcopy(baseline)
        bad["claims"][1]["claim_number"] = 8
        cases.append(("numbering", bad, "continuous_numbering"))

        bad = copy.deepcopy(baseline)
        bad["claims"][0]["depends_on"] = [2]
        cases.append(("independent_dependency", bad, "independent_no_dependency"))

        bad = copy.deepcopy(baseline)
        bad["claims"][1]["depends_on"] = [99]
        cases.append(("missing_parent", bad, "dependency_exists"))

        bad = copy.deepcopy(baseline)
        bad["claims"][0]["depends_on"] = [2]
        bad["claims"][1]["depends_on"] = [1]
        cases.append(("cycle", bad, "no_dependency_cycle"))

        bad = copy.deepcopy(baseline)
        bad["claims"][2]["text"] = ""
        cases.append(("empty", bad, "nonempty_text"))

        bad = copy.deepcopy(baseline)
        bad["claims"][2]["text"] = "3. 根据权利要求2所述的方法，参见 CN123456789A。"
        cases.append(("publication", bad, "no_publication_or_link"))

        bad = copy.deepcopy(baseline)
        bad["claims"][2]["text"] = "3. 根据权利要求2所述的方法，其中各状态定义与TF-001一致。"
        cases.append(("internal_feature_id", bad, "no_internal_feature_id_in_text"))

        bad = copy.deepcopy(baseline)
        bad["claims"][2]["feature_ids"] = ["TF-999"]
        cases.append(("unknown_feature", bad, "known_feature_ids"))

        bad = copy.deepcopy(baseline)
        bad["claims"][2]["text"] = "3. 根据权利要求2所述的方法，其必然授权。"
        cases.append(("legal_conclusion", bad, "no_legal_conclusion"))

        bad = copy.deepcopy(baseline)
        bad["claims"][2]["text"] = "3. 根据权利要求2所述的方法，实测吞吐量提升37%。"
        cases.append(("unsupported_number", bad, "no_unsupported_measured_result"))

        for name, payload, expected_rule in cases:
            with self.subTest(name=name):
                report = validate_claims(
                    payload,
                    plan,
                    source_materials="没有实验数字。",
                )
                self.assertFalse(report["passed"])
                self.assertIn(expected_rule, {issue["rule"] for issue in report["issues"]})

    def test_professional_quality_gate_blocks_objective_claim_defects(self):
        _difference, plan, baseline = normalized_payloads()
        cases: list[tuple[str, dict, str]] = []

        bad = copy.deepcopy(baseline)
        bad["claims"][1]["text"] = bad["claims"][1]["text"].replace(
            "权利要求1",
            "权利要求3",
        )
        cases.append(
            ("reference_metadata", bad, "reference_matches_dependency")
        )

        bad = copy.deepcopy(baseline)
        bad["claims"][1]["text"] = bad["claims"][1]["text"].replace(
            "所述的方法",
            "所述的系统",
        )
        cases.append(
            ("subject_drift", bad, "claim_subject_consistency")
        )

        bad = copy.deepcopy(baseline)
        bad["claims"][1]["text"] = "2. 根据权利要求1所述的方法。"
        cases.append(
            ("empty_limitation", bad, "dependent_limitation_present")
        )

        bad = copy.deepcopy(baseline)
        bad["claims"][0]["text"] = bad["claims"][0]["text"].replace(
            "迁移方法",
            "迁移系统",
            1,
        )
        cases.append(
            ("independent_subject", bad, "claim_subject_consistency")
        )

        for name, payload, expected_rule in cases:
            with self.subTest(name=name):
                report = validate_claims(
                    payload,
                    plan,
                    source_materials=(
                        "材料包含双时间窗、写入预算、冷却状态、"
                        "版本核验、摘要核验和失败回退。"
                    ),
                )
                self.assertFalse(report["passed"])
                self.assertEqual(
                    report["professional_quality"]["status"],
                    "failed",
                )
                self.assertIn(
                    expected_rule,
                    {issue["rule"] for issue in report["issues"]},
                )

    def test_professional_quality_heuristics_remain_advisory(self):
        _difference, plan, claims = normalized_payloads()
        claims["claims"][1]["text"] = claims["claims"][1]["text"].replace(
            "执行所述缓存层间迁移",
            "例如，执行所述缓存层间迁移",
        )

        report = validate_claims(
            claims,
            plan,
            source_materials=(
                "材料包含双时间窗、写入预算、冷却状态、"
                "版本核验、摘要核验和失败回退。"
            ),
        )

        self.assertTrue(report["passed"], report["issues"])
        self.assertEqual(
            report["professional_quality"]["status"],
            "passed_with_advisories",
        )
        self.assertIn(
            "clarity_ambiguous_language",
            {warning["rule"] for warning in report["warnings"]},
        )


if __name__ == "__main__":
    unittest.main()
