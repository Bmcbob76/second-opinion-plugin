# Second Opinion - Multi-Model Review Plugin for Claude Code

Get second opinions from **multiple AI models** on your code, architecture, or questions.

## Why?

Different AI models have different training biases. What one misses, another catches:

- **Gemini** - Good at logical flow and large context analysis
- **GPT-4** - Strong on security and edge cases
- **Llama** - Open-source perspective, different training data
- **DeepSeek** - Excellent for complex algorithmic code

**Consensus = Confidence.** When all models agree, you know it's important.

## Installation

```bash
# Via Claude Code plugin command
/plugin install github:echo-omega-prime/second-opinion-plugin

# Or manually copy to your commands folder
cp -r commands/* ~/.claude/commands/
cp second_opinion.py ~/.claude/scripts/
```

## Usage

```bash
# Review a file
/second-opinion auth.py

# Review a design question
/second-opinion "Should I use microservices or monolith?"

# Review architecture
/second-opinion "Review my API design for scalability"
```

## Requirements

- Python 3.10+
- `httpx` package (`pip install httpx`)
- At least one API key:
  - `GOOGLE_API_KEY` / `GEMINI_API_KEY`
  - `GROQ_API_KEY`
  - `OPENAI_API_KEY`
  - `TOGETHER_API_KEY` (optional, for DeepSeek)

## Output

```
======================================================================
SECOND OPINION - Multi-Model Review Results
======================================================================

──────────────────────────────────────────────────────────────────────
## Gemini-1.5-Flash (Google) - 1842ms
──────────────────────────────────────────────────────────────────────
**Potential Issues:**
1. Missing input validation on line 45
2. SQL injection risk in query builder

**Improvements:**
1. Add rate limiting
2. Use parameterized queries

──────────────────────────────────────────────────────────────────────
## Llama-3.3-70b (Groq) - 523ms
──────────────────────────────────────────────────────────────────────
**Potential Issues:**
1. No error handling for network failures
2. Missing timeout configuration

[...continues with all models...]
```

## License

MIT License - Use freely, attribution appreciated.

## Author

Bobby Don McWilliams II
ECHO OMEGA PRIME | Authority 11.0 SOVEREIGN
