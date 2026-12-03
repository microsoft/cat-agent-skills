#!/usr/bin/env python3
"""Import idea JSON into the Dataverse Idea table."""

import argparse
import json
from datetime import date

from dataverse_common import dv_request, get_token, required_config


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--path", required=True)
    args = parser.parse_args()

    config = required_config()
    token = get_token(config)
    prefix = config["prefix"]
    status_values = {"New": 100000000, "In Progress": 100000001, "Completed": 100000002}
    priority_values = {"Low": 100000000, "Medium": 100000001, "High": 100000002}
    category_values = {
        "Process": 100000000,
        "Product": 100000001,
        "Technology": 100000002,
        "Customer Experience": 100000003,
        "Other": 100000004,
    }

    with open(args.path, "r", encoding="utf-8") as stream:
        data = json.load(stream)
    items = data if isinstance(data, list) else [data]
    for item in items:
        if not item.get("title"):
            print("Skipped idea without title")
            continue
        status = status_values.get(item.get("status"), 100000000)
        row = {
            f"{prefix}_title": item["title"],
            f"{prefix}_description": item.get("description"),
            f"{prefix}_submittedby": item.get("submittedBy"),
            f"{prefix}_submitteremail": item.get("submitterEmail"),
            f"{prefix}_businessvalue": item.get("businessValue"),
            f"{prefix}_source": item.get("source", "Copilot Studio"),
            f"{prefix}_conversationid": item.get("conversationId"),
            f"{prefix}_status": status,
            f"{prefix}_priority": priority_values.get(item.get("priority"), 100000001),
            f"{prefix}_category": category_values.get(item.get("category"), 100000004),
        }
        if status == 100000002:
            row[f"{prefix}_completedon"] = date.today().isoformat()
        dv_request(config, token, "POST", f"{prefix}_ideas", row)
        print("Stored:", item["title"])


if __name__ == "__main__":
    main()
