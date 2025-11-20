import pdfplumber
from typing import Dict, List
import re


class PDFExtractor:

    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path
        self.text = ""
        self.pages = []

    def extract_text(self) -> str:
        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                all_text = []

                for page_num, page in enumerate(pdf.pages, 1):
                    page_text = page.extract_text()

                    if page_text:
                        cleaned_text = self._clean_text(page_text)
                        all_text.append(cleaned_text)

                        self.pages.append(
                            {"page_number": page_num, "text": cleaned_text}
                        )

                self.text = "\n\n".join(all_text)
                print(f"Successfully extracted text from {len(self.pages)} pages")
                return self.text

        except Exception as e:
            print(f"Error extracting PDF: {str(e)}")
            raise

    def _clean_text(self, text: str) -> str:
        text = re.sub(r"\s+", " ", text)
        text = re.sub(r"^\d+\s*$", "", text, flags=re.MULTILINE)
        text = text.replace("\n\n\n", "\n\n")
        text = text.strip()
        return text

    def get_page_text(self, page_num: int) -> str:
        if 0 < page_num <= len(self.pages):
            return self.pages[page_num - 1]["text"]
        return ""

    def search_text(self, pattern: str) -> List[Dict]:
        matches = []

        for page in self.pages:
            found = re.finditer(pattern, page["text"], re.IGNORECASE)
            for match in found:
                matches.append(
                    {
                        "page": page["page_number"],
                        "text": match.group(0),
                        "context": self._get_context(
                            page["text"], match.start(), match.end()
                        ),
                    }
                )

        return matches

    def _get_context(
        self, text: str, start: int, end: int, context_chars: int = 100
    ) -> str:
        context_start = max(0, start - context_chars)
        context_end = min(len(text), end + context_chars)
        return text[context_start:context_end].strip()

    def get_statistics(self) -> Dict:
        return {
            "total_pages": len(self.pages),
            "total_characters": len(self.text),
            "total_words": len(self.text.split()),
            "avg_words_per_page": len(self.text.split()) // max(1, len(self.pages)),
        }


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        pdf_path = sys.argv[1]
        extractor = PDFExtractor(pdf_path)
        text = extractor.extract_text()

        print("\n" + "=" * 50)
        print("EXTRACTION STATISTICS")
        print("=" * 50)
        stats = extractor.get_statistics()
        for key, value in stats.items():
            print(f"{key}: {value}")

        print("\n" + "=" * 50)
        print("FIRST 500 CHARACTERS")
        print("=" * 50)
        print(text[:500])
    else:
        print("Usage: python extractor.py <pdf_path>")
