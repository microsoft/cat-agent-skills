import argparse
import collections
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import sys


ADMIN_CENTER_ALIASES = {
    'PackageId': 'Title ID',
    'DisplayName': 'Name',
    'ShortDescription': 'Description',
    'PublisherType': 'Publisher Type',
    'Distribution': 'Publisher Type',
    'CreatedDateTime': 'Date created',
    'LastModifiedDateTime': 'Last Modified',
    'AgentIdentityId': 'Entra agent ID',
    'CustomActions': 'Custom actions',
    'CustomActionList': 'Custom action list',
    'OneDriveAndSharePointItems': 'OneDrive and Sharepoint items',
    'GraphConnectorDetails': 'Graph connector details',
    'UploadedFiles': 'Uploaded files',
    'SuggestedPrompts': 'Suggested Prompts',
    'SharedGroupCount': 'Groups shared',
    'SharedUserCount': 'Users shared',
    'TotalRunTime': 'Run Time',
    'ActiveUsers': 'Active Users',
    'TotalSessions': 'Total sessions',
    'ExceptionRate': 'Exception rate',
    'LastUsedDateTime': 'Last used',
    'CreatorId': 'Creator Id',
    'CreatorUPN': 'Creator UPN',
    'EnvironmentId': 'Environment Id',
    'BotId': 'Bot Id',
    'FoundryResourceId': 'Foundry resource Id',
    'RiskLevel': 'Risk level',
}


def csv_document(source, expected_sha256=None):
    source = Path(source).resolve(strict=True)
    if source.stat().st_size > 256 * 1024 * 1024:
        raise ValueError('CSV exceeds the 256 MiB safety limit.')
    payload = source.read_bytes()
    digest = hashlib.sha256(payload).hexdigest()
    if expected_sha256 is not None and digest != expected_sha256.lower():
        raise ValueError('Source CSV changed; restart analysis with a new coverage register.')
    csv.field_size_limit(64 * 1024 * 1024)
    encoding = 'utf-16' if payload.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig'
    reader = csv.DictReader(io.StringIO(payload.decode(encoding), newline=''), strict=True)
    headers = reader.fieldnames or []
    if len(set(headers)) != len(headers) or any(not header.strip() for header in headers):
        raise ValueError('CSV requires unique, nonempty headers.')
    return source, digest, reader


def read_usage(source, expected_sha256=None):
    source, digest, reader = csv_document(source, expected_sha256)
    required = {'Agent ID', 'Agent name', 'Creator type', 'Active users (licensed)', 'Active users (unlicensed)', 'Responses sent to users', 'Last activity date (UTC)'}
    if not required.issubset(reader.fieldnames or []):
        raise ValueError('Usage report headers do not match the supported agent usage export.')
    records = {}
    count_columns = {
        'activeUsersLicensed': 'Active users (licensed)',
        'activeUsersUnlicensed': 'Active users (unlicensed)',
        'responsesSentToUsers': 'Responses sent to users',
    }
    for number, row in enumerate(reader, 1):
        if None in row or any(value is None for value in row.values()):
            raise ValueError('Usage record has a different field count from the header.')
        identifier = row['Agent ID']
        if not identifier.strip() or identifier in records:
            raise ValueError('Usage report contains a missing or repeated Agent ID.')
        metrics = {}
        for key, column in count_columns.items():
            value = row[column].strip()
            if value and not (value.isascii() and value.isdecimal()):
                raise ValueError('Usage counts must be nonnegative integers or blank.')
            metrics[key] = int(value) if value else None
        metrics['lastActivityDateUtc'] = row['Last activity date (UTC)'] or None
        records[identifier] = {'recordNumber': number, 'agentId': identifier, 'fields': row, 'metrics': metrics}
    return records, {'sourceFile': source.name, 'sha256': digest, 'totalRows': len(records), 'sourceHeaders': reader.fieldnames, 'csvReadComplete': True}


def read_inventory(source, offset=0, limit=100, metadata_path=None, expected_sha256=None, usage_path=None, expected_usage_sha256=None, usage_period=None):
    if offset < 0 or not 1 <= limit <= 200:
        raise ValueError('Offset must be nonnegative and limit must be 1-200.')
    if usage_path is None and (expected_usage_sha256 is not None or usage_period is not None):
        raise ValueError('Usage hash and period require a usage report.')
    source, digest, reader = csv_document(source, expected_sha256)
    headers = reader.fieldnames or []
    if {'Title ID', 'Name'}.issubset(headers):
        source_format = 'm365-admin-center'
        if metadata_path is not None:
            raise ValueError('Graph exporter metadata does not apply to an admin-center CSV.')
        aliases = {target: original for target, original in ADMIN_CENTER_ALIASES.items() if original in headers}
        if any(target in headers and target != original for target, original in aliases.items()):
            raise ValueError('Admin-center and normalized headers conflict.')
        if 'DetailStatus' in headers:
            raise ValueError('Ambiguous admin-center and Graph exporter headers.')
    elif {'PackageId', 'DisplayName', 'DetailStatus'}.issubset(headers):
        source_format = 'graph-exporter'
        aliases = {}
    else:
        raise ValueError('Expected admin-center Title ID/Name or Graph exporter PackageId/DisplayName/DetailStatus headers.')
    usage_records, usage_metadata = read_usage(usage_path, expected_usage_sha256) if usage_path is not None else ({}, None)
    identifiers = set()
    statuses = collections.Counter()
    items = []
    total = 0
    instruction_rows = 0
    for total, row in enumerate(reader, 1):
        if None in row or any(value is None for value in row.values()):
            raise ValueError('CSV record has a different field count from the header.')
        fields = {**row, **{target: row[original] for target, original in aliases.items()}}
        if source_format == 'm365-admin-center':
            fields['DetailStatus'] = 'NotReported'
        identifier = fields['PackageId']
        if not identifier.strip() or identifier in identifiers:
            raise ValueError('CSV contains a missing or repeated PackageId.')
        identifiers.add(identifier)
        statuses[fields['DetailStatus'] or 'Unknown'] += 1
        if fields.get('Instructions', '').strip() not in ('', '[]', 'null'):
            instruction_rows += 1
        if offset < total <= offset + limit:
            item = {'recordNumber': total, 'packageId': identifier, 'fields': fields}
            if usage_metadata is not None:
                item['usage'] = {'matchStatus': 'Matched' if identifier in usage_records else 'NotInUsageReport', 'reportRecord': usage_records.get(identifier)}
            items.append(item)
    if usage_metadata is not None:
        unmatched = [identifier for identifier in usage_records if identifier not in identifiers]
        matched = len(usage_records) - len(unmatched)
        usage_metadata.update({
            'joinKey': 'Exact case-sensitive inventory PackageId/Title ID = usage Agent ID; no name matching',
            'matchedInventoryCount': matched,
            'inventoryWithoutUsageCount': total - matched,
            'usageWithoutInventoryCount': len(unmatched),
            'unmatchedUsageIdsSample': unmatched[:100],
            'unmatchedUsageIdsTruncated': len(unmatched) > 100,
            'reportingPeriodUserSupplied': usage_period,
            'reportingPeriodVerified': False,
            'upstreamCoverageVerified': False,
            'missingUsageMeaning': 'Unknown or outside report scope; not zero, inactive, or retirement evidence',
        })
    source_metadata = None
    if metadata_path is not None:
        metadata_path = Path(metadata_path).resolve(strict=True)
        if metadata_path.stat().st_size > 1024 * 1024:
            raise ValueError('Metadata exceeds the 1 MiB safety limit.')
        supplied = json.loads(metadata_path.read_text(encoding='utf-8-sig'))
        if not isinstance(supplied, dict) or type(supplied.get('rowCount')) is not int or supplied['rowCount'] != total:
            raise ValueError('Metadata rowCount does not match the CSV.')
        allowed = ('schemaVersion', 'detailScope', 'rowCount', 'pageCount', 'detailCount', 'requestedDetailCount', 'skippedDetailCount', 'paginationComplete', 'exportComplete', 'detailComplete', 'inventoryComplete', 'startedAt', 'completedAt', 'csvOversizedCellCount')
        source_metadata = {key: supplied[key] for key in allowed if key in supplied}
    return {
        'metadata': {
            'sourceFile': source.name, 'sha256': digest, 'csvReadComplete': True,
            'sourceFormat': source_format, 'sourceHeaders': headers,
            'sourceColumnMap': {**{header: header for header in headers}, **aliases},
            'instructionEncoding': 'plain-text' if source_format == 'm365-admin-center' else 'json-or-text',
            'upstreamCoverageVerified': False,
            'totalRows': total, 'uniquePackageCount': len(identifiers),
            'detailStatuses': dict(statuses), 'instructionBearingRows': instruction_rows,
            'offset': offset, 'returnedRows': len(items),
            'nextOffset': offset + len(items) if offset + len(items) < total else None,
            'missingEvidenceColumns': [key for key in (('Instructions', 'Owner', 'Custom action list', 'OneDrive and Sharepoint items', 'Graph connector details', 'Groups shared', 'Users shared') if source_format == 'm365-admin-center' else ('Instructions', 'Capabilities', 'Owners', 'SharedWith', 'DetailRetrievedAt')) if key not in headers],
            'sourceMetadata': source_metadata,
            'usageReport': usage_metadata,
            'analysisComplete': False,
        },
        'items': items,
    }


def main():
    parser = argparse.ArgumentParser(description='Read a supplied inventory CSV into a bounded local JSON batch. No network or authentication.')
    parser.add_argument('--csv', required=True)
    parser.add_argument('--metadata')
    parser.add_argument('--offset', type=int, default=0)
    parser.add_argument('--limit', type=int, default=100)
    parser.add_argument('--expected-sha256')
    parser.add_argument('--usage', help='Optional agent usage CSV, joined by exact Agent ID only.')
    parser.add_argument('--expected-usage-sha256')
    parser.add_argument('--usage-period', help='Optional user-supplied reporting period/context; never inferred from the filename.')
    parser.add_argument('--output', required=True)
    arguments = parser.parse_args()
    try:
        result = read_inventory(arguments.csv, arguments.offset, arguments.limit, arguments.metadata, arguments.expected_sha256, arguments.usage, arguments.expected_usage_sha256, arguments.usage_period)
        serialized = json.dumps(result, ensure_ascii=False, indent=2)
        descriptor = os.open(arguments.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, 'w', encoding='utf-8', newline='\n') as output:
            output.write(serialized)
        print(f"Read {result['metadata']['totalRows']} CSV records; selected {len(result['items'])}. Analysis pending.")
    except (OSError, ValueError, csv.Error, UnicodeError):
        print('CSV read failed. Check inventory/usage headers, unique exact IDs, nonnegative usage counts, valid UTF-8 or BOM-marked UTF-16 CSV, unchanged source hashes, applicable metadata, batch bounds, and a new writable output path.', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())