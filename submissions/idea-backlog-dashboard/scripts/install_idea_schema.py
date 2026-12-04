#!/usr/bin/env python3
"""Create the Idea Backlog solution and Dataverse table."""

import argparse
import urllib.parse

from dataverse_common import dv_request, get_token, required_config


def label(text):
    return {
        "@odata.type": "Microsoft.Dynamics.CRM.Label",
        "LocalizedLabels": [{
            "@odata.type": "Microsoft.Dynamics.CRM.LocalizedLabel",
            "Label": text,
            "LanguageCode": 1033,
        }],
    }


def text_column(prefix, name, display, max_length=200, format_name="Text"):
    return {
        "@odata.type": "Microsoft.Dynamics.CRM.StringAttributeMetadata",
        "SchemaName": f"{prefix}_{name}",
        "MaxLength": max_length,
        "FormatName": {"Value": format_name},
        "DisplayName": label(display),
        "RequiredLevel": {"Value": "None"},
    }


def memo_column(prefix, name, display):
    return {
        "@odata.type": "Microsoft.Dynamics.CRM.MemoAttributeMetadata",
        "SchemaName": f"{prefix}_{name}",
        "MaxLength": 10000,
        "Format": "TextArea",
        "DisplayName": label(display),
        "RequiredLevel": {"Value": "None"},
    }


def picklist_column(prefix, name, display, options, default):
    return {
        "@odata.type": "Microsoft.Dynamics.CRM.PicklistAttributeMetadata",
        "SchemaName": f"{prefix}_{name}",
        "DisplayName": label(display),
        "RequiredLevel": {"Value": "None"},
        "DefaultFormValue": default,
        "OptionSet": {
            "@odata.type": "Microsoft.Dynamics.CRM.OptionSetMetadata",
            "IsGlobal": False,
            "OptionSetType": "Picklist",
            "Options": [
                {"Value": 100000000 + index, "Label": label(option)}
                for index, option in enumerate(options)
            ],
        },
    }


def exists(config, token, path, solution_name=None):
    try:
        dv_request(config, token, "GET", path, solution_name=solution_name)
        return True
    except RuntimeError as error:
        if "(404)" in str(error):
            return False
        raise


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--solution-name", default="IdeaBacklog")
    parser.add_argument("--publisher-unique-name", default="")
    args = parser.parse_args()

    config = required_config()
    token = get_token(config)
    prefix = config["prefix"]
    solution_name = args.solution_name

    filter_text = urllib.parse.quote(
        f"customizationprefix eq '{prefix}'", safe="$(),="
    )
    publishers = dv_request(
        config, token, "GET",
        "publishers?$select=publisherid,uniquename,customizationprefix&$filter=" + filter_text,
    ).get("value", [])
    if not publishers:
        raise RuntimeError(
            f"No publisher with prefix '{prefix}'. Create it in a solution publisher and re-run."
        )
    publisher = next(
        (item for item in publishers if item["uniquename"] == args.publisher_unique_name),
        publishers[0],
    ) if args.publisher_unique_name else publishers[0]

    solution_filter = urllib.parse.quote(
        f"uniquename eq '{solution_name}'", safe="$(),="
    )
    solutions = dv_request(
        config, token, "GET",
        "solutions?$select=solutionid&$filter=" + solution_filter,
    ).get("value", [])
    if not solutions:
        dv_request(config, token, "POST", "solutions", {
            "uniquename": solution_name,
            "friendlyname": "Idea Backlog",
            "version": "1.0.0.0",
            "publisherid@odata.bind": f"/publishers({publisher['publisherid']})",
        })
        print(f"Created solution {solution_name}")

    table = f"{prefix}_idea"
    if not exists(config, token, f"EntityDefinitions(LogicalName='{table}')?$select=LogicalName"):
        dv_request(config, token, "POST", "EntityDefinitions", {
            "@odata.type": "Microsoft.Dynamics.CRM.EntityMetadata",
            "SchemaName": table,
            "OwnershipType": "UserOwned",
            "HasNotes": True,
            "HasActivities": False,
            "DisplayName": label("Idea"),
            "DisplayCollectionName": label("Ideas"),
            "Description": label("Ideas captured by the Copilot Studio agent"),
            "Attributes": [{
                "@odata.type": "Microsoft.Dynamics.CRM.StringAttributeMetadata",
                "SchemaName": f"{prefix}_title",
                "IsPrimaryName": True,
                "RequiredLevel": {"Value": "ApplicationRequired"},
                "MaxLength": 200,
                "FormatName": {"Value": "Text"},
                "DisplayName": label("Title"),
            }],
        }, solution_name)
        print(f"Created table {table}")

    columns = [
        memo_column(prefix, "description", "Description"),
        picklist_column(prefix, "status", "Status", ["New", "In Progress", "Completed"], 100000000),
        picklist_column(prefix, "priority", "Priority", ["Low", "Medium", "High"], 100000001),
        picklist_column(prefix, "category", "Category", ["Process", "Product", "Technology", "Customer Experience", "Other"], 100000004),
        text_column(prefix, "submittedby", "Submitted By"),
        text_column(prefix, "submitteremail", "Submitter Email", 200, "Email"),
        memo_column(prefix, "businessvalue", "Business Value"),
        memo_column(prefix, "statusnotes", "Status Notes"),
        text_column(prefix, "source", "Source", 100),
        text_column(prefix, "conversationid", "Conversation Id", 100),
        {
            "@odata.type": "Microsoft.Dynamics.CRM.DateTimeAttributeMetadata",
            "SchemaName": f"{prefix}_completedon",
            "Format": "DateOnly",
            "DisplayName": label("Completed On"),
            "RequiredLevel": {"Value": "None"},
        },
    ]
    print("Columns:")
    for column in columns:
        logical_name = column["SchemaName"].lower()
        if exists(
            config, token,
            f"EntityDefinitions(LogicalName='{table}')/Attributes(LogicalName='{logical_name}')?$select=LogicalName",
            solution_name,
        ):
            print(f"  exists: {logical_name}")
        else:
            dv_request(
                config, token, "POST",
                f"EntityDefinitions(LogicalName='{table}')/Attributes",
                column,
                solution_name,
            )
            print(f"  added: {logical_name}")

    dv_request(config, token, "POST", "PublishAllXml", {}, solution_name)
    print(f"Done. Table: {table}  Solution: {solution_name}")
    print("Status values: 100000000=New, 100000001=In Progress, 100000002=Completed")


if __name__ == "__main__":
    main()
