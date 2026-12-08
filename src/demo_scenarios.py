"""Run and record the seven Phase I acceptance scenarios."""

import argparse
import json
from pathlib import Path
import platform
from tempfile import TemporaryDirectory

from src.placement_resource_finder import PlacementResourceFinder


# Each inner tuple is a separate conversation. UC3 compares independent sessions.
SCENARIOS = (
    ("UC1", "Store and recall a career goal",
     (("I want to become a software engineer and practice algorithms.",
       "Do you remember what I said about my goals?", "What was my earlier goal?"),),
     "Recall returns exactly the original goal and keeps the extracted role and skill."),
    ("UC2", "Find coding resources by meaning",
     (("Show me coding questions about trees and graphs.",),),
     "The technical interview guide appears among the first three results."),
    ("UC3", "Recommend resources using prior context",
     (("I am preparing for backend developer interviews and want to improve SQL.",
       "What resources do you recommend for me?"),
      ("My goal is to become a machine learning engineer.",
       "What resources do you recommend for me?")),
     "The identical follow-up ranks the database guide first for SQL and the ML guide first for ML."),
    ("UC4", "Find behavioral interview preparation",
     (("I need help preparing for behavioral interviews. How do I answer questions about handling disagreements at work?",),),
     "Behavioral Interview Tips ranks first and shows the STAR method."),
    ("UC5", "Find resources for a specific role",
     (("Show me resources for product management interviews.",),),
     "The Product Management Interview Guide ranks first."),
    ("N1", "Reject whitespace-only input",
     (("   ",),),
     "The bot asks for a question or goal and does not add conversation history."),
    ("N2", "Decline an unrelated query",
     (("What is tomorrow's weather?", "Find resources for workplace equity", "quit"),),
     "The weather query returns no resources, 'equity' does not quit, and the exact quit command ends the session."),
)


def check_result(scenario_id, inputs, responses, goals, context):
    last = responses[-1][-1]
    if scenario_id == "UC1":
        expected = [(inputs[0][0], "Software Engineer", "Data Structures and Algorithms")]
        return goals == expected and all(
            reply.splitlines()[1:] == [f"- {inputs[0][0]}"]
            for reply in responses[0][1:]
        )
    if scenario_id == "UC2":
        return any(f"{rank}. Technical Interview Preparation Guide" in last for rank in range(1, 4))
    if scenario_id == "UC3":
        return (
            "Using saved goal:" in responses[0][-1]
            and "Using saved goal:" in responses[1][-1]
            and "1. SQL and Database Interview Questions" in responses[0][-1]
            and "1. Machine Learning Interview Preparation" in responses[1][-1]
            and goals == [(inputs[1][0], "Machine Learning Engineer", "Machine Learning")]
        )
    if scenario_id == "UC4":
        return "1. Behavioral Interview Tips" in last and "STAR" in last
    if scenario_id == "UC5":
        return "1. Product Management Interview Guide" in last
    if scenario_id == "N1":
        return last == "Please enter a placement goal or a resource question." and not context
    return (
        responses[0][0].startswith("No relevant placement resources were found.")
        and responses[0][1] != "Session ended. Data saved."
        and last == "Session ended. Data saved."
    )


def run_scenarios(evidence_dir=None):
    results = []
    if evidence_dir:
        evidence_dir.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="p22-") as scratch:
        app = PlacementResourceFinder(Path(scratch) / "scenarios.sqlite3")
        app.initialize_system()
        for scenario_id, title, conversations, expected in SCENARIOS:
            transcript = [f"{scenario_id} — {title}", f"Expected: {expected}"]
            responses = []
            for session_number, user_inputs in enumerate(conversations, start=1):
                transcript += ["", f"Conversation {session_number} (new session)", app.start_session()]
                turns = []
                for user_input in user_inputs:
                    response = app.process_input(user_input)
                    transcript += [f"User: {user_input!r}", f"Assistant: {response}"]
                    turns.append(response)
                responses.append(turns)
            passed = check_result(
                scenario_id, conversations, responses,
                app.memory.retrieve_user_goals(), app.memory.get_conversation_context(),
            )
            status = "PASS" if passed else "FAIL"
            transcript += ["", f"Result: {status}"]
            print("\n".join(transcript), end="\n\n")
            filename = f"{scenario_id}.txt"
            if evidence_dir:
                (evidence_dir / filename).write_text("\n".join(transcript) + "\n", encoding="utf-8")
            results.append({
                "id": scenario_id, "title": title, "inputs": conversations, "expected": expected,
                "actual": responses, "result": status, "evidence": filename,
            })
    if evidence_dir:
        summary = {"python": platform.python_version(), "platform": platform.system(),
                   "scenarios": results}
        (evidence_dir / "results.json").write_text(
            json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8",
        )
    count = sum(result["result"] == "PASS" for result in results)
    print(f"{count}/{len(results)} scenarios passed.")
    return count == len(results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence-dir", type=Path, help="Write a transcript per scenario and results.json")
    args = parser.parse_args()
    return 0 if run_scenarios(args.evidence_dir) else 1


if __name__ == "__main__":
    raise SystemExit(main())
