import argparse
import json
import os
from typing import Dict, List, Tuple


def load_jsonl(path: str) -> List[Dict]:
    rows: List[Dict] = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))
    return rows


def build_recommendations(rows: List[Dict]) -> List[Dict]:
    by_user: Dict[int, Dict] = {}

    for row in rows:
        user_id = int(row["userId"])
        cluster = int(row["cluster"])
        rank = int(row.get("rank", 0))

        rec = {
            "movie_id": int(row["movieId"]),
            "movie_title": row.get("title", ""),
            "score": float(row.get("score", 0.0)),
        }

        if user_id not in by_user:
            by_user[user_id] = {
                "user_id": user_id,
                "cluster": cluster,
                "recommendations": [],
            }

        by_user[user_id]["cluster"] = cluster
        by_user[user_id]["recommendations"].append({"_rank": rank, **rec})

    output: List[Dict] = []
    for user_id in sorted(by_user.keys()):
        item = by_user[user_id]
        recs_sorted = sorted(item["recommendations"], key=lambda r: r["_rank"])
        item["recommendations"] = [
            {k: v for k, v in rec.items() if k != "_rank"} for rec in recs_sorted
        ]
        output.append(item)

    return output


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convierte recommendations_top10.jsonl en JSON por usuario para el API REST."
    )
    parser.add_argument(
        "--input",
        default="outputs/recommender/k_8/recommendations_top10.jsonl",
        help="JSONL generado por Spark con recomendaciones por usuario",
    )
    parser.add_argument(
        "--output",
        default="outputs/recommender/k_8/recommendations_by_user.json",
        help="Ruta del JSON final esperado por el API",
    )
    args = parser.parse_args()

    rows = load_jsonl(args.input)
    result = build_recommendations(rows)

    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"JSON listo: {args.output} (usuarios: {len(result)})")


if __name__ == "__main__":
    main()
