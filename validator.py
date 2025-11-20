from typing import List, Dict


class RuleValidator:

    RULES = [
        {
            "rule": "Act must define key terms",
            "description": "Look for a definitions section or embedded definitions of key terms like 'universal credit', 'claimant', 'standard allowance', etc.",
        },
        {
            "rule": "Act must specify eligibility criteria",
            "description": "Look for sections describing who is eligible to receive benefits, including age requirements, financial conditions, or other qualifying criteria.",
        },
        {
            "rule": "Act must specify responsibilities of the administering authority",
            "description": "Look for sections describing what the Secretary of State, Department, or other authority must do (e.g., 'must exercise', 'must secure', 'must increase').",
        },
        {
            "rule": "Act must include enforcement or penalties",
            "description": "Look for sections about penalties, sanctions, compliance requirements, or enforcement mechanisms for violations.",
        },
        {
            "rule": "Act must include payment calculation or entitlement structure",
            "description": "Look for sections describing how benefit amounts are calculated, payment rates, allowances, or formulas for determining entitlements.",
        },
        {
            "rule": "Act must include record-keeping or reporting requirements",
            "description": "Look for sections requiring records to be kept, reports to be filed, assessments to be carried out, or information to be provided.",
        },
    ]

    def __init__(self):
        self.results = []

    def get_rules(self) -> List[Dict]:
        return self.RULES

    def validate_results(self, results: List[Dict]) -> Dict:
        self.results = results

        total_rules = len(results)
        passed = sum(1 for r in results if r.get("status") == "pass")
        failed = sum(1 for r in results if r.get("status") == "fail")
        errors = sum(1 for r in results if r.get("status") == "error")

        avg_confidence = sum(r.get("confidence", 0) for r in results) / max(
            1, total_rules
        )

        summary = {
            "total_rules": total_rules,
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "pass_rate": f"{(passed / total_rules * 100):.1f}%",
            "average_confidence": round(avg_confidence, 1),
            "validation_results": results,
        }

        return summary

    def print_validation_report(self, summary: Dict):
        print("\n" + "=" * 60)
        print("LEGISLATIVE RULE VALIDATION REPORT")
        print("=" * 60)

        print(f"\nTotal Rules Checked: {summary['total_rules']}")
        print(f"Passed: {summary['passed']}")
        print(f"Failed: {summary['failed']}")
        print(f"Errors: {summary['errors']}")
        print(f"Pass Rate: {summary['pass_rate']}")
        print(f"Average Confidence: {summary['average_confidence']}%")

        print("\n" + "-" * 60)
        print("DETAILED RESULTS")
        print("-" * 60)

        for i, result in enumerate(summary["validation_results"], 1):
            status_symbol = {
                "pass": "[PASS]",
                "fail": "[FAIL]",
                "error": "[ERROR]",
            }.get(result.get("status"), "[UNKNOWN]")

            print(f"\n{i}. {result.get('rule', 'Unknown Rule')}")
            print(
                f"   Status: {result.get('status', 'unknown').upper()} {status_symbol}"
            )
            print(f"   Evidence: {result.get('evidence', 'No evidence provided')}")
            print(f"   Confidence: {result.get('confidence', 0)}%")

        print("\n" + "=" * 60)

    def export_validation_json(self, summary: Dict, filepath: str):
        import json

        try:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(summary, f, indent=2, ensure_ascii=False)
            print(f"Validation results exported to {filepath}")
        except Exception as e:
            print(f"Error exporting validation results: {str(e)}")
            raise


if __name__ == "__main__":
    validator = RuleValidator()

    print("Defined Rules:")
    for i, rule in enumerate(validator.get_rules(), 1):
        print(f"\n{i}. {rule['rule']}")
        print(f"   Looking for: {rule['description']}")
