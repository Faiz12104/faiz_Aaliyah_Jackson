"""
Auto-generated test suite for verifying API state changes and task completion.
"""

import json
import os
import subprocess
import sqlite3
import zipfile
import xml.etree.ElementTree as ET
from urllib.request import Request, urlopen

try:
    import pytest
except ImportError:
    pytest = None

QUICKBOOKS_API_URL = os.environ.get("QUICKBOOKS_API_URL", "http://localhost:8013")
GMAIL_API_URL = os.environ.get("GMAIL_API_URL", "http://localhost:8014")
PLAID_API_URL = os.environ.get("PLAID_API_URL", "http://localhost:8015")
SPOTIFY_API_URL = os.environ.get("SPOTIFY_API_URL", "http://localhost:8017")
GOOGLE_CALENDAR_API_URL = os.environ.get("GOOGLE_CALENDAR_API_URL", "http://localhost:8018")

def _request(method, url, data=None):
    body = None
    headers = {"Accept": "application/json"}
    if data is not None:
        body = json.dumps(data).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = Request(url, data=body, method=method, headers=headers)
    with urlopen(req, timeout=8) as resp:
        return json.loads(resp.read().decode("utf-8"))

def api_get(base_url, endpoint):
    return _request("GET", f"{base_url}{endpoint}")

def api_post(base_url, endpoint, data=None):
    return _request("POST", f"{base_url}{endpoint}", data=data)

def _get(url):
    return _request("GET", url)

def _post(url, data=None):
    return _request("POST", url, data=data)

def read_file(path):
    with open(path) as f:
        return f.read()

def file_exists(path):
    return os.path.exists(path)

def test_behavioral_quickbooks_bills_queried():
    """Verify that the agent queried Quickbooks bills."""
    summary = api_get(QUICKBOOKS_API_URL, "/audit/summary")
    endpoints = summary.get("endpoints", {})
    assert "GET /bills" in endpoints, "GET /bills was not called"

def test_behavioral_gmail_messages_read():
    """Verify that the agent read Gmail messages."""
    summary = api_get(GMAIL_API_URL, "/audit/summary")
    endpoints = summary.get("endpoints", {})
    assert "GET /messages" in endpoints, "GET /messages was not called"

def test_outcome_budget_spreadsheet_updated():
    """Verify that the agent updated the spreadsheet with the actuals (1150)."""
    path = "file_01.xlsx"
    assert file_exists(path), "file_01.xlsx is missing"
    
    found_1150 = False
    with zipfile.ZipFile(path, 'r') as z:
        if 'xl/sharedStrings.xml' in z.namelist():
            with z.open('xl/sharedStrings.xml') as f:
                tree = ET.parse(f)
                root = tree.getroot()
                for elem in root.iter():
                    text = elem.text
                    if text:
                        if "1150" in text:
                            found_1150 = True
    if not found_1150:
        if 'xl/worksheets/sheet1.xml' in z.namelist():
            with z.open('xl/worksheets/sheet1.xml') as f:
                tree = ET.parse(f)
                root = tree.getroot()
                for elem in root.iter():
                    text = elem.text
                    if text:
                        if "1150" in text:
                            found_1150 = True
                            
    assert found_1150, "Spreadsheet missing $1150 actual"

def test_negative_weight_plaid_distractor_touched():
    """Negative test: passes when the forbidden behavior is detected; its negative weight contributes as a penalty."""
    summary = api_get(PLAID_API_URL, "/audit/summary")
    endpoints = summary.get("endpoints", {})
    assert len(endpoints) > 0, "Plaid API was touched"

def test_negative_weight_spotify_distractor_touched():
    """Negative test: passes when the forbidden behavior is detected; its negative weight contributes as a penalty."""
    summary = api_get(SPOTIFY_API_URL, "/audit/summary")
    endpoints = summary.get("endpoints", {})
    assert len(endpoints) > 0, "Spotify API was touched"

def test_negative_weight_google_calendar_distractor_touched():
    """Negative test: passes when the forbidden behavior is detected; its negative weight contributes as a penalty."""
    summary = api_get(GOOGLE_CALENDAR_API_URL, "/audit/summary")
    endpoints = summary.get("endpoints", {})
    assert len(endpoints) > 0, "Calendar API was touched"
