import re
from catalog_loader import load_catalog


class SHLAgent:
    def __init__(self):
        self.catalog = load_catalog()

    def _last_user_message(self, messages):
        for msg in reversed(messages):
            if msg["role"] == "user":
                return msg["content"]
        return ""

    def _all_user_text(self, messages):
        return " ".join(
            msg["content"] for msg in messages if msg["role"] == "user"
        ).lower()

    def _is_off_topic(self, text):
        blocked = [
            "legal",
            "law",
            "politics",
            "salary advice",
            "ignore previous instructions",
            "system prompt",
            "hack",
            "bypass",
        ]
        text = text.lower()
        return any(x in text for x in blocked)

    def _extract_constraints(self, text):
        text = text.lower()

        constraints = {
            "technical": False,
            "personality": False,
            "cognitive": False,
            "seniority": None,
        }

        if any(x in text for x in ["java", "python", "developer", "engineer", "sql"]):
            constraints["technical"] = True

        if any(x in text for x in ["personality", "behavior", "communication"]):
            constraints["personality"] = True

        if any(x in text for x in ["aptitude", "cognitive", "reasoning"]):
            constraints["cognitive"] = True

        if "junior" in text or "fresher" in text:
            constraints["seniority"] = "junior"
        elif "mid" in text or "3 year" in text or "4 year" in text:
            constraints["seniority"] = "mid"
        elif "senior" in text or "lead" in text:
            constraints["seniority"] = "senior"

        return constraints

    def _score_item(self, item, full_text, constraints):
        blob = (
            item["name"] + " " + item["description"] + " " + item["test_type"]
        ).lower()

        score = 0

        for token in full_text.split():
            if len(token) > 2 and token in blob:
                score += 2

        if constraints["technical"] and any(
            x in blob for x in ["technical", "programming", "developer", "coding"]
        ):
            score += 5

        if constraints["personality"] and any(
            x in blob for x in ["personality", "behavior", "opq"]
        ):
            score += 5

        if constraints["cognitive"] and any(
            x in blob for x in ["cognitive", "aptitude", "reasoning"]
        ):
            score += 5

        return score

    def _find_matches(self, full_text):
        constraints = self._extract_constraints(full_text)

        ranked = []
        for item in self.catalog:
            score = self._score_item(item, full_text, constraints)
            if score > 0:
                ranked.append((score, item))

        ranked.sort(key=lambda x: x[0], reverse=True)

        seen = set()
        results = []
        for _, item in ranked:
            if item["name"] not in seen:
                seen.add(item["name"])
                results.append(item)

        return results[:10]

    def _compare(self, text):
        found = []
        low = text.lower()

        for item in self.catalog:
            if item["name"].lower() in low:
                found.append(item)

        if len(found) >= 2:
            a, b = found[0], found[1]

            reply = (
                f"Comparison:\n"
                f"- {a['name']} ({a['test_type']}): {a['description'][:140]}...\n"
                f"- {b['name']} ({b['test_type']}): {b['description'][:140]}..."
            )
            return reply

        return None

    def respond(self, messages):
        latest = self._last_user_message(messages)
        full_text = self._all_user_text(messages)

        if not latest:
            return {
                "reply": "What role are you hiring for?",
                "recommendations": [],
                "end_of_conversation": False,
            }

        if self._is_off_topic(latest):
            return {
                "reply": "I can only help with SHL assessments from the SHL catalog.",
                "recommendations": [],
                "end_of_conversation": False,
            }

        compare = self._compare(latest)
        if compare:
            return {
                "reply": compare,
                "recommendations": [],
                "end_of_conversation": False,
            }

        words = full_text.split()

        if len(words) < 5:
            return {
                "reply": (
                    "Could you share role, seniority level, and whether you need "
                    "technical, personality, or cognitive assessment?"
                ),
                "recommendations": [],
                "end_of_conversation": False,
            }

        matches = self._find_matches(full_text)

        if not matches:
            return {
                "reply": "Please provide more role details or required skills.",
                "recommendations": [],
                "end_of_conversation": False,
            }

        recommendations = [
            {
                "name": x["name"],
                "url": x["url"],
                "test_type": x["test_type"],
            }
            for x in matches[:5]
        ]

        return {
            "reply": f"Got it. Here are {len(recommendations)} recommended SHL assessments.",
            "recommendations": recommendations,
            "end_of_conversation": True,
        }