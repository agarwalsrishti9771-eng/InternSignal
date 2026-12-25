"""Build everything: classify postings, load SQLite, run the SQL, write the dashboard.

    python src/build.py                                    # uses the real postings
    python src/build.py --input data/sample_postings.csv   # uses the made-up test set
"""
import argparse
import json
import re
import sqlite3
from pathlib import Path

import pandas as pd

from classify import RULES, classify

ROOT = Path(__file__).parent.parent
REQUIRED = ["posting_id", "title", "employer", "industry", "location", "work_mode",
            "date_collected", "source_url", "authorization_text", "expected_signal", "is_sample"]


def load_and_classify(path):
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise SystemExit(f"{path} is missing these columns: {', '.join(missing)}")
    if df.empty:
        raise SystemExit(f"{path} has no postings yet.")
    if df["posting_id"].duplicated().any():
        raise SystemExit("posting_id must be unique. Fix the duplicates and run again.")
    # A blank is_sample means a real posting.
    df["is_sample"] = (df["is_sample"].str.strip() == "1").astype(int)
    results = pd.DataFrame([classify(t) for t in df["authorization_text"]])
    df["split"] = df["split"] if "split" in df.columns else ""
    return pd.concat([df[REQUIRED + ["split"]], results], axis=1)


def run_queries(con):
    """Run each '-- name: x' block in analysis.sql and return {name: DataFrame}."""
    text = (ROOT / "sql" / "analysis.sql").read_text(encoding="utf-8")
    parts = re.split(r"^-- name: (\w+)\s*$", text, flags=re.M)[1:]
    return {name: pd.read_sql_query(sql, con) for name, sql in zip(parts[::2], parts[1::2])}


def write_dashboard(df, results):
    cards = df.reindex(columns=["posting_id", "title", "employer", "industry", "location",
                                "authorization_text", "source_url", "signal", "label",
                                "expected_signal", "split"]).fillna("")
    payload = {
        "rules": RULES,
        "is_sample": bool(df["is_sample"].any()),
        "postings": cards.to_dict("records"),
        "industries": results["signal_by_industry"].to_dict("records"),
        "reasons": results["reasons"].to_dict("records"),
        "mix": results["signal_mix"].to_dict("records"),
    }
    html = (ROOT / "dashboard" / "template.html").read_text(encoding="utf-8")
    data = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    out = ROOT / "docs" / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(html.replace("/*DATA*/null", data), encoding="utf-8")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--input", default=str(ROOT / "data" / "postings.csv"))
    args = ap.parse_args()

    df = load_and_classify(args.input)
    con = sqlite3.connect(ROOT / "data" / "internsignal.db")
    try:
        con.executescript((ROOT / "sql" / "schema.sql").read_text(encoding="utf-8"))
        df.to_sql("postings", con, if_exists="append", index=False)
        con.commit()
        results = run_queries(con)
    finally:
        con.close()

    for name, table in results.items():
        print(f"\n== {name} ==\n{table.to_string(index=False)}")
    labelled = df[df["expected_signal"] != ""]
    if len(labelled):
        same = int((labelled["expected_signal"] == labelled["signal"]).sum())
        print(f"\nRules match the expected signal on {same} of {len(labelled)} postings.")
    print(f"Dashboard written to {write_dashboard(df, results).relative_to(ROOT)}")


if __name__ == "__main__":
    main()
