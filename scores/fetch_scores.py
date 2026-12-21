import sys

import matplotlib.pyplot as plt
import requests

API_URL = "http://localhost:8000/scores.json"


def fetch_scores(url=API_URL):
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    return resp.json()


def clean_scores(records):
    valid, rejected = [], []
    for r in records:
        name, score = r.get("student"), r.get("score")
        if (isinstance(name, str) and name.strip()
                and isinstance(score, (int, float)) and not isinstance(score, bool)
                and 0 <= score <= 100):
            valid.append({"student": name.strip(), "score": score})
        else:
            rejected.append(r)
    return valid, rejected


def plot_scores(valid, average, path="scores_chart.png"):
    names = [r["student"] for r in valid]
    scores = [r["score"] for r in valid]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.bar(names, scores)
    ax.bar_label(bars)
    ax.axhline(average, linestyle="--", color="gray", label=f"Average {average:.2f}")
    ax.set_ylim(0, 110)
    ax.set_xlabel("Student")
    ax.set_ylabel("Score")
    ax.set_title("Maths test scores")
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    print("Saved chart to", path)


if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else API_URL
    valid, rejected = clean_scores(fetch_scores(url))
    for r in rejected:
        print("Skipped bad record:", r)
    if not valid:
        sys.exit("No valid scores to average.")
    average = sum(r["score"] for r in valid) / len(valid)
    print(f"{len(valid)} valid scores, average {average:.2f}")
    plot_scores(valid, average)