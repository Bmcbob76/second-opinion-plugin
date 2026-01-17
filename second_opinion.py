#!/usr/bin/env python3
"""
SECOND OPINION - Multi-Model Review System
Gets perspectives from Gemini, GPT-4, and Groq/Llama on code or questions.

Usage:
    python second_opinion.py "Review this code" --file auth.py
    python second_opinion.py "Is this architecture good?"
    python second_opinion.py --file mycode.py

Commander: Bobby Don McWilliams II
Authority: 11.0 SOVEREIGN
"""

import asyncio
import json
import argparse
import sys
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass
from datetime import datetime

try:
    import httpx
    HAS_HTTPX = True
except ImportError:
    HAS_HTTPX = False
    print("Warning: httpx not installed. Run: pip install httpx")

try:
    from loguru import logger
except ImportError:
    import logging
    logger = logging.getLogger(__name__)

# Constants
KEYCHAIN_PATH = Path("O:/ECHO_OMEGA_PRIME/config/echo_x_complete_api_keychain.env")
TIMEOUT_SECONDS = 90
SEPARATOR = "=" * 70


@dataclass
class Opinion:
    """Single model's opinion"""
    model: str
    provider: str
    opinion: Optional[str] = None
    error: Optional[str] = None
    latency_ms: float = 0


@dataclass
class SecondOpinionResult:
    """Consolidated results from all models"""
    target: str
    opinions: List[Opinion]
    timestamp: str
    consensus: List[str]
    unique_suggestions: Dict[str, List[str]]
    conflicts: List[str]


class SecondOpinionEngine:
    """Engine for getting second opinions from multiple AI models"""

    def __init__(self):
        self.api_keys: Dict[str, str] = {}
        self._load_api_keys()

    def _load_api_keys(self) -> None:
        """Load API keys from keychain"""
        if KEYCHAIN_PATH.exists():
            for line in KEYCHAIN_PATH.read_text().splitlines():
                if "=" in line and not line.startswith("#"):
                    key, value = line.split("=", 1)
                    self.api_keys[key.strip()] = value.strip().strip('"')
            logger.info(f"Loaded {len(self.api_keys)} API keys")

    async def get_gemini_opinion(self, content: str) -> Opinion:
        """Get Gemini's opinion via Google AI API"""
        start = datetime.now()
        api_key = self.api_keys.get("GOOGLE_API_KEY") or self.api_keys.get("GEMINI_API_KEY")

        if not api_key:
            return Opinion(model="Gemini-1.5-Flash", provider="Google", error="No GOOGLE_API_KEY found")

        prompt = f"""You are a senior code reviewer. Analyze the following and provide:
1. **Potential Issues**: Bugs, security concerns, edge cases
2. **Improvements**: Performance, readability, maintainability suggestions
3. **Missing Elements**: What should be added?
4. **Best Practices**: What's done well, what violates conventions?

Be specific and actionable. Here's the content to review:

{content}"""

        try:
            async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS) as client:
                response = await client.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}",
                    json={"contents": [{"parts": [{"text": prompt}]}]}
                )

                latency = (datetime.now() - start).total_seconds() * 1000

                if response.status_code == 200:
                    data = response.json()
                    text = data.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "")
                    return Opinion(model="Gemini-1.5-Flash", provider="Google", opinion=text, latency_ms=latency)

                return Opinion(model="Gemini-1.5-Flash", provider="Google", error=f"API error: {response.status_code}", latency_ms=latency)
        except Exception as e:
            return Opinion(model="Gemini-1.5-Flash", provider="Google", error=str(e))

    async def get_groq_opinion(self, content: str) -> Opinion:
        """Get Groq/Llama opinion (fastest)"""
        start = datetime.now()
        api_key = self.api_keys.get("GROQ_API_KEY")

        if not api_key:
            return Opinion(model="Llama-3.3-70b", provider="Groq", error="No GROQ_API_KEY found")

        prompt = f"""You are a senior code reviewer. Analyze the following and provide:
1. **Potential Issues**: Bugs, security concerns, edge cases
2. **Improvements**: Performance, readability, maintainability suggestions
3. **Missing Elements**: What should be added?
4. **Best Practices**: What's done well, what violates conventions?

Be specific and actionable. Here's the content to review:

{content}"""

        try:
            async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS) as client:
                response = await client.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                    json={
                        "model": "llama-3.3-70b-versatile",
                        "messages": [{"role": "user", "content": prompt}],
                        "temperature": 0.7,
                        "max_tokens": 4096
                    }
                )

                latency = (datetime.now() - start).total_seconds() * 1000

                if response.status_code == 200:
                    data = response.json()
                    text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                    return Opinion(model="Llama-3.3-70b", provider="Groq", opinion=text, latency_ms=latency)

                return Opinion(model="Llama-3.3-70b", provider="Groq", error=f"API error: {response.status_code}", latency_ms=latency)
        except Exception as e:
            return Opinion(model="Llama-3.3-70b", provider="Groq", error=str(e))

    async def get_openai_opinion(self, content: str) -> Opinion:
        """Get GPT-4 opinion"""
        start = datetime.now()
        api_key = self.api_keys.get("OPENAI_API_KEY")

        if not api_key:
            return Opinion(model="GPT-4-Turbo", provider="OpenAI", error="No OPENAI_API_KEY found")

        prompt = f"""You are a senior code reviewer. Analyze the following and provide:
1. **Potential Issues**: Bugs, security concerns, edge cases
2. **Improvements**: Performance, readability, maintainability suggestions
3. **Missing Elements**: What should be added?
4. **Best Practices**: What's done well, what violates conventions?

Be specific and actionable. Here's the content to review:

{content}"""

        try:
            async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS) as client:
                response = await client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                    json={
                        "model": "gpt-4-turbo-preview",
                        "messages": [{"role": "user", "content": prompt}],
                        "temperature": 0.7,
                        "max_tokens": 4096
                    }
                )

                latency = (datetime.now() - start).total_seconds() * 1000

                if response.status_code == 200:
                    data = response.json()
                    text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                    return Opinion(model="GPT-4-Turbo", provider="OpenAI", opinion=text, latency_ms=latency)

                return Opinion(model="GPT-4-Turbo", provider="OpenAI", error=f"API error: {response.status_code}", latency_ms=latency)
        except Exception as e:
            return Opinion(model="GPT-4-Turbo", provider="OpenAI", error=str(e))

    async def get_together_opinion(self, content: str) -> Opinion:
        """Get Together AI opinion (Mixtral/DeepSeek)"""
        start = datetime.now()
        api_key = self.api_keys.get("TOGETHER_API_KEY")

        if not api_key:
            return Opinion(model="DeepSeek-V3", provider="Together", error="No TOGETHER_API_KEY found")

        prompt = f"""You are a senior code reviewer. Analyze the following and provide:
1. **Potential Issues**: Bugs, security concerns, edge cases
2. **Improvements**: Performance, readability, maintainability suggestions
3. **Missing Elements**: What should be added?
4. **Best Practices**: What's done well, what violates conventions?

Be specific and actionable. Here's the content to review:

{content}"""

        try:
            async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS) as client:
                response = await client.post(
                    "https://api.together.xyz/v1/chat/completions",
                    headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                    json={
                        "model": "deepseek-ai/DeepSeek-V3",
                        "messages": [{"role": "user", "content": prompt}],
                        "temperature": 0.7,
                        "max_tokens": 4096
                    }
                )

                latency = (datetime.now() - start).total_seconds() * 1000

                if response.status_code == 200:
                    data = response.json()
                    text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                    return Opinion(model="DeepSeek-V3", provider="Together", opinion=text, latency_ms=latency)

                return Opinion(model="DeepSeek-V3", provider="Together", error=f"API error: {response.status_code}", latency_ms=latency)
        except Exception as e:
            return Opinion(model="DeepSeek-V3", provider="Together", error=str(e))

    async def get_all_opinions(self, content: str, include_together: bool = False) -> List[Opinion]:
        """Get opinions from all models in parallel"""
        tasks = [
            self.get_gemini_opinion(content),
            self.get_groq_opinion(content),
            self.get_openai_opinion(content),
        ]

        if include_together:
            tasks.append(self.get_together_opinion(content))

        results = await asyncio.gather(*tasks, return_exceptions=True)

        opinions = []
        for r in results:
            if isinstance(r, Opinion):
                opinions.append(r)
            elif isinstance(r, Exception):
                opinions.append(Opinion(model="Unknown", provider="Unknown", error=str(r)))

        return opinions

    def analyze_consensus(self, opinions: List[Opinion]) -> tuple:
        """Analyze opinions for consensus and conflicts"""
        # This is a simplified analysis - in practice you'd use NLP
        consensus = []
        unique = {}
        conflicts = []

        for op in opinions:
            if op.opinion:
                unique[op.model] = op.opinion

        return consensus, unique, conflicts


def format_results(opinions: List[Opinion], target: str) -> str:
    """Format opinions for display"""
    output = []
    output.append(f"\n{SEPARATOR}")
    output.append("SECOND OPINION - Multi-Model Review Results")
    output.append(SEPARATOR)
    output.append(f"\nTarget: {target[:100]}{'...' if len(target) > 100 else ''}")
    output.append(f"Timestamp: {datetime.now().isoformat()}")
    output.append("")

    for op in opinions:
        output.append(f"\n{'─' * 70}")
        output.append(f"## {op.model} ({op.provider}) - {op.latency_ms:.0f}ms")
        output.append('─' * 70)

        if op.error:
            output.append(f"ERROR: {op.error}")
        elif op.opinion:
            output.append(op.opinion)
        else:
            output.append("No response received")

    output.append(f"\n{SEPARATOR}")
    output.append("END OF SECOND OPINIONS")
    output.append(SEPARATOR)

    return "\n".join(output)


async def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Get second opinions from multiple AI models",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python second_opinion.py --file auth.py
    python second_opinion.py "Is this a good architecture?"
    python second_opinion.py --file code.py --include-together
        """
    )

    parser.add_argument("question", nargs="*", help="Question or content to review")
    parser.add_argument("--file", "-f", help="File to review")
    parser.add_argument("--include-together", "-t", action="store_true", help="Include Together AI (DeepSeek)")
    parser.add_argument("--json", "-j", action="store_true", help="Output as JSON")

    args = parser.parse_args()

    # Determine content to review
    content = ""

    if args.file:
        file_path = Path(args.file)
        if file_path.exists():
            content = f"File: {args.file}\n\n```\n{file_path.read_text()}\n```"
        else:
            print(f"Error: File not found: {args.file}")
            sys.exit(1)

    if args.question:
        question = " ".join(args.question)
        if content:
            content = f"{question}\n\n{content}"
        else:
            content = question

    if not content:
        print("Error: Provide a question or --file to review")
        parser.print_help()
        sys.exit(1)

    # Get opinions
    print(f"\nGetting second opinions from multiple AI models...")
    print(f"This may take 10-30 seconds...\n")

    engine = SecondOpinionEngine()
    opinions = await engine.get_all_opinions(content, include_together=args.include_together)

    # Output results
    if args.json:
        result = {
            "target": content[:500],
            "timestamp": datetime.now().isoformat(),
            "opinions": [
                {
                    "model": op.model,
                    "provider": op.provider,
                    "opinion": op.opinion,
                    "error": op.error,
                    "latency_ms": op.latency_ms
                }
                for op in opinions
            ]
        }
        print(json.dumps(result, indent=2))
    else:
        print(format_results(opinions, content[:200]))


if __name__ == "__main__":
    if not HAS_HTTPX:
        print("Error: httpx is required. Install with: pip install httpx")
        sys.exit(1)

    asyncio.run(main())
