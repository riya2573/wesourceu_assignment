# Legislative Analysis Agent

AI-powered agent that analyzes legislative documents, extracts key information, and validates compliance against predefined rules.

## Overview

This tool automates the analysis of legislative documents (PDFs) by:

- Extracting and cleaning text from PDFs
- Generating AI-powered summaries
- Identifying key legislative sections
- Validating against 6 compliance rules

**LLM Provider:** Groq  
**Model:** Llama 3.3 70B

## Quick Start

```bash
# 1. Clone and setup
git clone <repo-url>
cd websourceu_assignment
python -m venv venv
source venv/Scripts/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure API key
cp .env.example .env
# Edit .env and add: GROQ_API_KEY=your_key_here
# Get key: https://console.groq.com/keys

# 4. Run analysis
python main.py --pdf data/your_document.pdf --report
```

## Features

- **PDF Text Extraction**: Clean text extraction with statistics
- **AI Summarization**: 5-10 bullet point summaries
- **Section Extraction**: Identifies 7 key legislative components
- **Rule Validation**: Checks compliance against 6 legislative requirements
- **JSON Output**: Structured, machine-readable results

## Installation

### Requirements

- Python 3.9+
- Groq API key (free at https://console.groq.com)

### Dependencies

```txt
groq==0.11.0
httpx==0.27.0
pdfplumber==0.11.4
python-dotenv==1.0.0
```

Install with: `pip install -r requirements.txt`

## Usage

### Basic Usage

```bash
python main.py --pdf path/to/document.pdf
```

### With Detailed Report

```bash
python main.py --pdf path/to/document.pdf --report
```

### Custom Output Directory

```bash
python main.py --pdf path/to/document.pdf --output results/
```

## Project Structure

```
.
├── main.py              # Main orchestrator
├── extractor.py         # PDF text extraction
├── analyzer.py          # LLM-powered analysis
├── validator.py         # Rule validation
├── requirements.txt     # Python dependencies
├── .env                 # API configuration (gitignored)
├── .env.example         # Environment template
└── output/              # Analysis results
    └── legislative_analysis.json
```

## Configuration

Create a `.env` file with your API key:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Get a free API key from [Groq Console](https://console.groq.com/keys).

## Output Format

Results are saved as JSON with the following structure:

```json
{
  "metadata": { "pdf_file": "...", "analysis_date": "...", "model": "..." },
  "extracted_text": "Full document text...",
  "extraction_stats": { "total_pages": 19, "total_words": 5234 },
  "summary": ["Bullet point 1", "Bullet point 2", ...],
  "legislative_sections": {
    "definitions": "...",
    "obligations": "...",
    "responsibilities": "...",
    "eligibility": "...",
    "payments": "...",
    "penalties": "...",
    "record_keeping": "..."
  },
  "rule_validation": {
    "total_rules": 6,
    "passed": 6,
    "pass_rate": "100%",
    "validation_results": [...]
  }
}
```

## Troubleshooting

### "GROQ_API_KEY not found"

- Ensure `.env` file exists in project root
- Verify API key is correct
- No spaces or quotes around the key

### "Module not found"

```bash
source venv/bin/activate
pip install -r requirements.txt
```

### "Model decommissioned"

- Update `analyzer.py` line 23 with latest model
- Check available models: https://console.groq.com/docs/models

## Technical Stack

| Component      | Technology    |
| -------------- | ------------- |
| Language       | Python 3.9+   |
| PDF Processing | pdfplumber    |
| LLM Provider   | Groq API      |
| Model          | Llama 3.3 70B |
| Output Format  | JSON          |

## Performance

- **Runtime**: ~45-60 seconds per document
- **API Calls**: 8 total (1 summary + 1 sections + 6 rule validations)
- **Rate Limit**: 30 requests/minute

## License

MIT License

## Author

Developed for NIYAMR AI 48-Hour Internship Assignment
