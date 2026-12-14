"""Runs all 5 assessment questions and saves outputs to outputs/results.json."""
import json
from src import config
from src.rag import answer

QUESTIONS = [
    "What exact service-credit percentage is owed to enterprise customers if monthly cluster uptime falls to 99.2%?",
    "When error code ERR_PG_REPLICA_LAG is triggered, what is the maximum replication-lag threshold, in seconds, before automatic failover begins?",
    "What is TitanCloud's current stock ticker price on the NASDAQ exchange?",
    "How many minutes does the L1 On-Call Engineer have to acknowledge a Severity-1 (P0) alert before it is escalated to the VP of Infrastructure?",
    "What is the approved procedure for replacing a cracked screen on a company-issued iPhone 15?",
]

if __name__ == "__main__":
    results = []
    for i, q in enumerate(QUESTIONS, 1):
        r = answer(q)
        results.append({"question_no": f"Q{i}", "question": q, **r})
        print(f"Q{i}: {q}\nAnswer : {r['answer']}\nSources: {r['sources']}\n")
    config.OUTPUT_DIR.mkdir(exist_ok=True)
    (config.OUTPUT_DIR / "results.json").write_text(json.dumps(results, indent=2))
    print("Saved to outputs/results.json")
