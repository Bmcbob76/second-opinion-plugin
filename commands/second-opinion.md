---
name: second-opinion
description: Get second opinions from Gemini, GPT-4, and Groq/Llama on code or questions
arguments:
  - name: target
    description: File path or question to review (optional - can be interactive)
    required: false
---

# Second Opinion - Multi-Model Review

Get perspectives from **3-4 different AI models** on your code, architecture, or questions.

## Why Use This?

Different AI models have different training data and biases. What Claude misses, Gemini might catch. What GPT-4 overlooks, Llama might flag. **Consensus = confidence. Unique catches = valuable insights.**

## Models Used

| Model | Provider | Speed | Strength |
|-------|----------|-------|----------|
| Gemini 1.5 Flash | Google | ~2s | Logic, patterns, large context |
| Llama 3.3 70B | Groq | ~0.5s | Ultra-fast, open-source perspective |
| GPT-4 Turbo | OpenAI | ~5s | Security, edge cases, polish |
| DeepSeek V3 | Together | ~3s | Complex code analysis (optional) |

## How to Execute

### Run the Python Script

```bash
# Review a file
python second_opinion.py --file "{{ target }}"

# Review a question/design
python second_opinion.py "{{ target }}"

# Include 4th model (Together AI / DeepSeek)
python second_opinion.py --file "{{ target }}" --include-together

# JSON output for automation
python second_opinion.py --file "{{ target }}" --json
```

## Interpreting Results

After getting all opinions, synthesize them:

1. **Consensus Items** - All models agree = HIGH priority, definitely fix
2. **Unique Catches** - Only one model found = Review carefully, might be important
3. **Conflicts** - Models disagree = YOU decide based on context
4. **Action Items** - Prioritized improvements based on consensus weight

## Example Usage

```
/second-opinion auth.py
/second-opinion "Is using JWT for session management a good choice?"
/second-opinion src/api/routes.ts
/second-opinion "Review my database schema for a social media app"
```

## Required API Keys (any one works)

Set in your environment or keychain:
- `GOOGLE_API_KEY` or `GEMINI_API_KEY` - For Gemini
- `GROQ_API_KEY` - For Llama (fastest)
- `OPENAI_API_KEY` - For GPT-4
- `TOGETHER_API_KEY` - For DeepSeek (optional)
