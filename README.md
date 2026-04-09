# Closing-Agent-Manufacturing-2

A Python-based **Contact Identification Agent** for manufacturing sales. Given a target company and a list of people, the agent ranks and surfaces the highest-priority contacts for a closing conversation — procurement officers, VPs, directors, and other decision-makers.

## Features

- Scores each contact by role seniority and relevance to manufacturing procurement
- Flags decision-makers automatically
- Returns a ranked list of top-priority contacts for outreach
- Fully typed with `dataclasses`; no external runtime dependencies

## Quick Start

```bash
# Install test dependencies
pip install -r requirements.txt

# Run with a JSON input file
python main.py --input examples/sample_input.json

# Or pass data inline
python main.py \
  --company '{"name": "Bolt Corp", "industry": "Manufacturing"}' \
  --contacts '[{"name": "Tom Hardy", "title": "CPO", "email": "tom@bolt.com"}]'

# Save output to a file
python main.py --input examples/sample_input.json --output results.json
```

## Input Format

```json
{
  "company": {
    "name": "Acme Mfg",
    "industry": "Industrial Manufacturing",
    "size": "500-1000",
    "website": "https://acme.example.com",
    "location": "Detroit, MI"
  },
  "contacts": [
    {
      "name": "Jane Smith",
      "title": "VP Procurement",
      "email": "jane@acme.example.com",
      "phone": "555-0001",
      "linkedin": "linkedin.com/in/janesmith"
    }
  ]
}
```

## Output Format

```json
{
  "company": { ... },
  "identified_contacts": [ ... ],
  "priority_contacts": [ ... ],
  "total_contacts_found": 5,
  "identification_summary": "Identified 5 contact(s) at Acme Mfg. ..."
}
```

## Running Tests

```bash
python -m pytest tests/ -v
```

## Project Structure

```
.
├── agent/
│   ├── __init__.py
│   ├── models.py        # Contact, Company, IdentificationResult dataclasses
│   └── identifier.py   # Scoring and ranking logic
├── examples/
│   └── sample_input.json
├── tests/
│   └── test_identifier.py
├── main.py              # CLI entry point
└── requirements.txt
```