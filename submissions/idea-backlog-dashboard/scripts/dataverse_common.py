"""Shared Dataverse authentication and REST helpers."""

import os
import urllib.error
import urllib.parse
import urllib.request
import json


def required_config():
    names = (
        "DATAVERSE_ENV_URL",
        "DATAVERSE_TENANT_ID",
        "DATAVERSE_CLIENT_ID",
        "DATAVERSE_CLIENT_SECRET",
        "DATAVERSE_PUBLISHER_PREFIX",
    )
    missing = [name for name in names if not os.getenv(name)]
    if missing:
        raise RuntimeError("Missing environment variables: " + ", ".join(missing))
    return {
        "url": os.environ["DATAVERSE_ENV_URL"].rstrip("/"),
        "tenant": os.environ["DATAVERSE_TENANT_ID"],
        "client": os.environ["DATAVERSE_CLIENT_ID"],
        "secret": os.environ["DATAVERSE_CLIENT_SECRET"],
        "prefix": os.environ["DATAVERSE_PUBLISHER_PREFIX"].lower(),
    }


def get_token(config):
    body = urllib.parse.urlencode({
        "grant_type": "client_credentials",
        "client_id": config["client"],
        "client_secret": config["secret"],
        "scope": config["url"] + "/.default",
    }).encode()
    request = urllib.request.Request(
        f"https://login.microsoftonline.com/{config['tenant']}/oauth2/v2.0/token",
        data=body,
        method="POST",
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    with urllib.request.urlopen(request) as response:
        return json.load(response)["access_token"]


def dv_request(config, token, method, path, body=None, solution_name=None):
    headers = {
        "Authorization": "Bearer " + token,
        "OData-MaxVersion": "4.0",
        "OData-Version": "4.0",
        "Accept": "application/json",
        "Content-Type": "application/json; charset=utf-8",
    }
    if solution_name:
        headers["MSCRM.SolutionUniqueName"] = solution_name
    data = None if body is None else json.dumps(body).encode("utf-8")
    request = urllib.request.Request(
        config["url"] + "/api/data/v9.2/" + path,
        data=data,
        method=method,
        headers=headers,
    )
    try:
        with urllib.request.urlopen(request) as response:
            raw = response.read()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", "replace")
        raise RuntimeError(f"Dataverse {method} {path} failed ({error.code}): {detail}") from error
