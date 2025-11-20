import os
from groq import Groq
from typing import Dict, List
import json


class LegislativeAnalyzer:

    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found in environment or arguments")

        self.client = Groq(api_key=self.api_key)
        self.model = "llama-3.3-70b-versatile"

    def summarize_act(self, full_text: str) -> List[str]:
        print("Generating summary with Groq AI...")

        max_chars = 25000
        if len(full_text) > max_chars:
            full_text = full_text[:max_chars] + "...[truncated]"

        prompt = f"""Analyze the following legislative text and provide a concise summary in exactly 5-10 bullet points.

Focus on:
- Purpose of the Act
- Key definitions
- Eligibility criteria
- Obligations and responsibilities
- Enforcement elements

Legislative Text:
{full_text}

Provide ONLY the bullet points, no additional text. Each bullet should start with a dash (-).
Do NOT include any introduction or conclusion, ONLY the bullet points."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=2000,
            )

            summary_text = response.choices[0].message.content

            bullets = [
                line.strip().lstrip("-").lstrip("•").strip()
                for line in summary_text.split("\n")
                if line.strip()
                and (line.strip().startswith("-") or line.strip().startswith("•"))
            ]

            if len(bullets) == 0:
                bullets = [
                    line.strip()
                    for line in summary_text.split("\n")
                    if line.strip() and len(line.strip()) > 20
                ][:7]

            print(f"Generated {len(bullets)} summary points")
            return bullets

        except Exception as e:
            print(f"Error generating summary: {str(e)}")
            raise

    def extract_legislative_sections(self, full_text: str) -> Dict[str, str]:
        print("Extracting legislative sections...")

        max_chars = 25000
        if len(full_text) > max_chars:
            full_text = full_text[:max_chars] + "...[truncated]"

        prompt = f"""Analyze the following legislative text and extract information for each category below.

For each category, provide a clear, concise summary of what the Act says. If a category is not explicitly covered, write "Not explicitly specified in this Act."

Legislative Text:
{full_text}

Extract the following and respond ONLY with valid JSON (no markdown, no code blocks):

{{
  "definitions": "Key terms and definitions in the Act",
  "obligations": "Obligations placed on individuals or entities",
  "responsibilities": "Responsibilities of the administering authority",
  "eligibility": "Eligibility criteria for benefits/services",
  "payments": "Payment calculations or entitlement structures",
  "penalties": "Penalties or enforcement mechanisms",
  "record_keeping": "Record-keeping or reporting requirements"
}}

IMPORTANT: Respond with ONLY the JSON object, no other text, no markdown, no code blocks."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
                max_tokens=3000,
            )

            response_text = response.choices[0].message.content.strip()

            if "```json" in response_text:
                response_text = (
                    response_text.split("```json")[1].split("```")[0].strip()
                )
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()

            start = response_text.find("{")
            end = response_text.rfind("}")
            if start != -1 and end != -1:
                response_text = response_text[start : end + 1]

            sections = json.loads(response_text)

            print("Extracted all legislative sections")
            return sections

        except json.JSONDecodeError as e:
            print(f"Error parsing JSON response: {str(e)}")
            print(f"Raw response: {response_text[:200]}...")
            raise
        except Exception as e:
            print(f"Error extracting sections: {str(e)}")
            raise

    def analyze_for_rule(
        self, full_text: str, rule: str, rule_description: str
    ) -> Dict:
        max_chars = 20000
        if len(full_text) > max_chars:
            full_text = full_text[:max_chars] + "...[truncated]"

        prompt = f"""Analyze the following legislative text to determine if it meets this requirement:

Rule: {rule}

What to look for: {rule_description}

Legislative Text:
{full_text}

Respond with ONLY valid JSON in this exact format (no markdown, no code blocks):
{{
  "rule": "{rule}",
  "status": "pass or fail",
  "evidence": "Specific section reference or explanation",
  "confidence": 85
}}

IMPORTANT: 
- status must be exactly "pass" or "fail"
- confidence must be a number between 0-100
- Be strict: only mark as "pass" if there is clear, explicit evidence
- Respond with ONLY the JSON, nothing else"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
                max_tokens=500,
            )

            response_text = response.choices[0].message.content.strip()

            if "```json" in response_text:
                response_text = (
                    response_text.split("```json")[1].split("```")[0].strip()
                )
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()

            start = response_text.find("{")
            end = response_text.rfind("}")
            if start != -1 and end != -1:
                response_text = response_text[start : end + 1]

            result = json.loads(response_text)

            if "confidence" in result:
                result["confidence"] = int(float(result["confidence"]))

            return result

        except Exception as e:
            print(f"Error analyzing rule '{rule}': {str(e)}")
            return {
                "rule": rule,
                "status": "error",
                "evidence": f"Analysis error: {str(e)}",
                "confidence": 0,
            }

    def batch_analyze_rules(self, full_text: str, rules: List[Dict]) -> List[Dict]:
        print(f"Validating {len(rules)} rules...")
        results = []

        for i, rule_def in enumerate(rules, 1):
            print(f"  Checking rule {i}/{len(rules)}: {rule_def['rule'][:50]}...")
            result = self.analyze_for_rule(
                full_text, rule_def["rule"], rule_def["description"]
            )
            results.append(result)

        print("Completed rule validation")
        return results


if __name__ == "__main__":
    from dotenv import load_dotenv

    load_dotenv()

    analyzer = LegislativeAnalyzer()

    sample_text = """
    Universal Credit Act 2025
    
    Section 1: Definitions
    - "Universal Credit" means the benefit established under this Act
    - "Claimant" means a person who applies for universal credit
    
    Section 2: Eligibility
    Persons eligible for universal credit must be aged 18 or over and meet financial conditions.
    
    Section 3: Payments
    Payments shall be calculated based on standard allowances as specified in regulations.
    """

    print("Testing summarization with Groq...")
    summary = analyzer.summarize_act(sample_text)
    print(f"Summary: {summary}")
