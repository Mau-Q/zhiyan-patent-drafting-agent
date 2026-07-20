from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from patent_agent.adapters.cnipa import SearchResult
from patent_agent.cnipa_benchmark import (
    BenchmarkFixtureAdapter,
    load_benchmark,
    load_fixture_results,
    normalize_publication_number,
    run_benchmark,
)
from patent_agent.errors import ParseError


ROOT = Path(__file__).resolve().parents[1]
BENCHMARK = ROOT / "benchmarks/cnipa_recall_v1.json"
FIXTURE = ROOT / "benchmarks/fixtures/cnipa_recall_fixture_v1.json"


class PartialAdapter(BenchmarkFixtureAdapter):
    def search(self, query: str) -> SearchResult:
        if query == "缓存迁移":
            return SearchResult(
                query=query,
                status="timeout",
                result_count=0,
                records=[],
                error_type="TimeoutExpired",
                error_message="test timeout",
                elapsed_seconds=1.0,
            )
        return super().search(query)


class CnipaBenchmarkTests(unittest.TestCase):
    def test_public_seed_and_fixture_contract_compute_recall_not_hit_count(self):
        benchmark = load_benchmark(BENCHMARK)
        self.assertEqual(len(benchmark["cases"]), 3)
        adapter = BenchmarkFixtureAdapter(load_fixture_results(FIXTURE))
        report = run_benchmark(
            BENCHMARK,
            adapter,
            mode="fixture",
            top_k=3,
            fixture_path=FIXTURE,
        )

        self.assertEqual(report["measurement_status"], "fixture_contract_only")
        self.assertEqual(report["known_relevant_patent_count"], 5)
        self.assertFalse(
            report["interpretation"]["fixture_is_real_recall_measurement"]
        )
        aggregates = {
            row["strategy_id"]: row for row in report["aggregates"]
        }
        self.assertEqual(aggregates["baseline"]["macro_recall_at_k"], 0.5)
        self.assertEqual(aggregates["baseline"]["micro_recall_at_k"], 0.4)
        self.assertEqual(
            aggregates["focused_core_terms"]["micro_recall_at_k"],
            1.0,
        )
        self.assertEqual(
            aggregates["focused_core_terms"][
                "micro_recall_delta_vs_baseline"
            ],
            0.6,
        )
        self.assertEqual(
            aggregates["synonym_expansion"]["micro_recall_at_k"],
            1.0,
        )
        self.assertEqual(
            aggregates["synonym_expansion"][
                "micro_recall_delta_vs_baseline"
            ],
            0.6,
        )
        first_source = report["cases"][0]["strategies"][0][
            "pooled_top_k_records"
        ][0]["source_name"]
        self.assertEqual(
            first_source,
            "Benchmark fixture snapshot (not live CNIPA)",
        )
        self.assertEqual(
            report["unsupported_strategies"][0]["status"],
            "not_evaluable_with_current_adapter",
        )

    def test_selected_strategies_and_output_hashes_are_persisted(self):
        with tempfile.TemporaryDirectory() as td:
            output = Path(td) / "report.json"
            report = run_benchmark(
                BENCHMARK,
                BenchmarkFixtureAdapter(load_fixture_results(FIXTURE)),
                mode="fixture",
                top_k=1,
                fixture_path=FIXTURE,
                output_path=output,
                selected_strategy_ids={"baseline", "feature_combination"},
            )
            persisted = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(
            report["selected_strategy_ids"],
            ["baseline", "feature_combination"],
        )
        self.assertEqual(report["output_path"], str(output))
        self.assertEqual(persisted["benchmark_sha256"], report["benchmark_sha256"])
        self.assertEqual(persisted["fixture_sha256"], report["fixture_sha256"])
        self.assertNotIn("output_path", persisted)

    def test_report_does_not_overwrite_existing_evidence(self):
        with tempfile.TemporaryDirectory() as td:
            output = Path(td) / "report.json"
            output.write_text("{}\n", encoding="utf-8")
            with self.assertRaisesRegex(ParseError, "output already exists"):
                run_benchmark(
                    BENCHMARK,
                    BenchmarkFixtureAdapter(load_fixture_results(FIXTURE)),
                    mode="fixture",
                    fixture_path=FIXTURE,
                    output_path=output,
                )
            self.assertEqual(output.read_text(encoding="utf-8"), "{}\n")

    def test_partial_real_external_results_are_lower_bound_only(self):
        report = run_benchmark(
            BENCHMARK,
            PartialAdapter(load_fixture_results(FIXTURE)),
            mode="real_cnipa",
            selected_strategy_ids={"baseline"},
        )
        self.assertEqual(report["measurement_status"], "real_partial")
        self.assertFalse(report["external_complete"])
        self.assertTrue(
            report["interpretation"]["real_partial_is_lower_bound_only"]
        )

    def test_normalizes_publication_number_and_rejects_unknown_strategy(self):
        self.assertEqual(
            normalize_publication_number("cn 113-434139 a"),
            "CN113434139A",
        )
        with self.assertRaisesRegex(ParseError, "unknown benchmark strategy_id"):
            run_benchmark(
                BENCHMARK,
                BenchmarkFixtureAdapter(load_fixture_results(FIXTURE)),
                mode="fixture",
                fixture_path=FIXTURE,
                selected_strategy_ids={"missing"},
            )
        with self.assertRaisesRegex(ParseError, "no explicit result entry"):
            BenchmarkFixtureAdapter({}).search("缺失查询")


if __name__ == "__main__":
    unittest.main()
