candidates = [
    {"name": "Varun", "score": 85},
    {"name": "Rahul", "score": 72},
    {"name": "Priya", "score": 95}
]

ranked = sorted(
    candidates,
    key=lambda x: x["score"],
    reverse=True
)

print("\n===== FINAL RANKING =====\n")

for i, candidate in enumerate(ranked, start=1):
    print(
        f"Rank {i}: {candidate['name']} "
        f"({candidate['score']})"
    )