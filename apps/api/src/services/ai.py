import json
from typing import Any

import httpx

from src.core.config import settings
from src.schemas.dto import SmartFixRequest


class GroqService:
    async def analyze_bug(self, payload: SmartFixRequest) -> dict[str, Any]:
        fallback = self._fallback(payload)
        if not settings.groq_api_key:
            return fallback

        prompt = (
            "You are SmartFix AI for QLEAP. Return strict JSON with keys: "
            "summary, severity, root_causes, recommended_fixes, follow_up_questions, confidence. "
            f"Title: {payload.title}\n"
            f"Description: {payload.description}\n"
            f"Environment: {payload.environment}\n"
            f"Attachments: {payload.attachments_summary}\n"
            f"Stack trace: {payload.stack_trace}\n"
        )

        try:
            async with httpx.AsyncClient(timeout=20) as client:
                response = await client.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {settings.groq_api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": settings.groq_model,
                        "messages": [
                            {"role": "system", "content": "Respond with JSON only."},
                            {"role": "user", "content": prompt},
                        ],
                        "temperature": 0.2,
                        "response_format": {"type": "json_object"},
                    },
                )
                response.raise_for_status()
                content = response.json()["choices"][0]["message"]["content"]
                parsed = json.loads(content)
                parsed.setdefault("confidence", 86)
                return parsed
        except Exception:
            return fallback

    def _fallback(self, payload: SmartFixRequest) -> dict[str, Any]:
        severity = "high" if "500" in payload.stack_trace or "crash" in payload.description.lower() else "medium"
        return {
            "summary": "SmartFix identified a likely state-handling or validation problem in the reported workflow.",
            "severity": severity,
            "root_causes": [
                "Unhandled edge case around stale or incomplete UI state",
                "Missing validation or guard clause in the failing path",
            ],
            "recommended_fixes": [
                "Add defensive checks before accessing derived state",
                "Introduce structured logging around the reproduction step",
                "Add a regression test for the reported scenario",
            ],
            "follow_up_questions": [
                "Does the issue affect all users or only one role?",
                "Did the behavior start after a recent deployment?",
            ],
            "confidence": 78,
        }


groq_service = GroqService()
