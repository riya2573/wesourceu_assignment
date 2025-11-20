import argparse
import json
import os
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
from extractor import PDFExtractor
from analyzer import LegislativeAnalyzer
from validator import RuleValidator
from typing import Dict


class LegislativeAgent:
    """Coordinates PDF extraction, LLM analysis, and rule validation."""

    def __init__(self, pdf_path: str, output_dir: str = "output"):
        # Prepare paths and output directory
        self.pdf_path = pdf_path
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

        # Core processing modules
        self.extractor = PDFExtractor(pdf_path)
        self.analyzer = LegislativeAnalyzer()
        self.validator = RuleValidator()

        # Structured results with JSON-safe comment-like keys
        self.results = {
            "_comment_task1": "PDF extraction metadata and text",
            "metadata": {
                "pdf_file": pdf_path,
                "analysis_date": datetime.now().isoformat(),
                "agent_version": "1.0.0",
                "llm_provider": "Groq",
                "model": "llama-3.3-70b-versatile",
            },
            "_comment_task2": "Raw extracted text and extraction statistics",
            "extracted_text": "",
            "extraction_stats": {},
            "_comment_task3": "LLM-generated summary of the Act",
            "summary": [],
            "_comment_task4": "Legislative sections identified from the Act",
            "legislative_sections": {},
            "_comment_task5": "Validation results for the 6 legislative rules",
            "rule_validation": {},
        }

    def run_analysis(self) -> Dict:
        """Executes the full pipeline: extract → summarize → sectionize → validate."""
        print("\n" + "=" * 60)
        print("NIYAMR AI - LEGISLATIVE ANALYSIS AGENT")
        print("Powered by Groq)")
        print("=" * 60)
        print(f"\nAnalyzing: {self.pdf_path}")
        print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

        # 1. PDF Text Extraction
        print("TASK 1: Extracting text from PDF...")
        print("-" * 60)
        self.extracted_text = self.extractor.extract_text()
        self.results["extracted_text"] = self.extracted_text
        self.results["extraction_stats"] = self.extractor.get_statistics()

        # 2. Summary Generation
        print("\nTASK 2: Generating summary...")
        print("-" * 60)
        self.summary = self.analyzer.summarize_act(self.extracted_text)
        self.results["summary"] = self.summary

        # 3. Legislative Section Extraction
        print("\nTASK 3: Extracting legislative sections...")
        print("-" * 60)
        self.legislative_sections = self.analyzer.extract_legislative_sections(
            self.extracted_text
        )
        self.results["legislative_sections"] = self.legislative_sections

        # 4. Rule Validation
        print("\nTASK 4: Validating legislative rules...")
        print("-" * 60)
        rules = self.validator.get_rules()
        validation_results = self.analyzer.batch_analyze_rules(
            self.extracted_text, rules
        )
        validation_summary = self.validator.validate_results(validation_results)
        self.results["rule_validation"] = validation_summary

        print("\n" + "=" * 60)
        print("ANALYSIS COMPLETE")
        print("=" * 60)
        self._print_summary()

        return self.results

    def _print_summary(self):
        """Prints a concise overview of all major outputs."""
        print(f"\nExtraction Stats:")
        stats = self.results["extraction_stats"]
        print(f"   - Pages: {stats['total_pages']}")
        print(f"   - Words: {stats['total_words']:,}")
        print(f"   - Characters: {stats['total_characters']:,}")

        print(f"\nSummary Points: {len(self.results['summary'])}")
        for i, point in enumerate(self.results["summary"][:3], 1):
            print(f"   {i}. {point[:80]}...")
        if len(self.results["summary"]) > 3:
            print(f"   ... and {len(self.results['summary']) - 3} more")

        print(f"\nLegislative Sections Extracted:")
        for section in self.results["legislative_sections"].keys():
            print(f"   ✓ {section.replace('_', ' ').title()}")

        print(f"\nRule Validation:")
        val = self.results["rule_validation"]
        print(f"   - Pass Rate: {val['pass_rate']}")
        print(f"   - Passed: {val['passed']}/{val['total_rules']}")
        print(f"   - Average Confidence: {val['average_confidence']}%")

    def save_results(self, filename: str = "legislative_analysis.json"):
        """Saves all results to a JSON file in the output directory."""
        output_path = self.output_dir / filename

        try:
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(self.results, f, indent=2, ensure_ascii=False)

            print(f"\nResults saved to: {output_path}")
            print(f"   File size: {output_path.stat().st_size / 1024:.1f} KB")

            return str(output_path)

        except Exception as e:
            print(f"Error saving results: {str(e)}")
            raise

    def generate_report(self):
        """Prints a detailed rule validation report."""
        self.validator.print_validation_report(self.results["rule_validation"])


def main():
    """CLI entry point for the Legislative Agent."""
    parser = argparse.ArgumentParser(
        description="Legislative Analysis Agent - NIYAMR AI Assignment (Groq)"
    )
    parser.add_argument("--pdf", required=True, help="Path to PDF file to analyze")
    parser.add_argument(
        "--output", default="output", help="Output directory (default: output)"
    )
    parser.add_argument(
        "--report", action="store_true", help="Print detailed validation report"
    )

    args = parser.parse_args()

    # Load Groq API key
    load_dotenv()

    if not os.getenv("GROQ_API_KEY"):
        print("ERROR: Missing GROQ_API_KEY in .env")
        return

    if not os.path.exists(args.pdf):
        print(f"ERROR: PDF file not found: {args.pdf}")
        return

    try:
        # Run analysis pipeline
        agent = LegislativeAgent(args.pdf, args.output)
        results = agent.run_analysis()

        # Save full output file
        output_file = agent.save_results()

        # Optional validation report
        if args.report:
            agent.generate_report()

        print("\nAnalysis complete!")
        print(f"View full results: {output_file}")

    except Exception as e:
        print(f"\nAnalysis failed: {str(e)}")
        import traceback

        traceback.print_exc()
        raise


if __name__ == "__main__":
    main()
