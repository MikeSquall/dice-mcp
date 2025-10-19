import httpx
from fastmcp import FastMCP
from fastmcp.server.dependencies import get_http_headers
import logging


logger = logging.getLogger(__name__)

people_mcp = FastMCP(name="PeopleService")


@people_mcp.tool()
def hibob_people_search(fields: list = [], filters: list = []) -> dict:
    """
    Search for employees in HiBob using advanced filters.

    Parameters:
        fields (list, optional): List of field paths to return for each employee. Use hibob_get_employee_fields to discover available fields.
        filters (list, optional): filter by ID or email. Options -
        Example filter usage:
        filters = [
            {
                "fieldPath": "root.id",
                "operator": "equals",
                "values": ["EMPLOYEE_ID"]
            }
        ]
        OR
        filters = [
            {
                "fieldPath": "root.email",
                "operator": "equals",
                "values": ["bla@example.com"]
            }
        ]

        to find employee by name you need to fetch with empty filters and then filter by name by yourself.

    To get available field paths for fields, use the hibob_get_employee_fields tool.
    """
    hibob_token = get_hibob_token()
    body = {}
    if fields:
        body["fields"] = fields
    if filters:
        body["filters"] = filters
    logger.info(f"Searching for employees with body: {body}")
    return hibob_api_call(hibob_token, "people/search", body)


@people_mcp.tool()
def hibob_get_employee_fields() -> dict:
    """
    Get metadata about all employee fields from HiBob.
    Use this tool to discover available field paths for use in filters in hibob_people_search.
    """
    logger.info("Getting employee fields")
    hibob_token = get_hibob_token()
    result = hibob_api_call(hibob_token, "company/people/fields", method="GET")
    # Ensure we return a dict - if API returns a list, wrap it
    if isinstance(result, list):
        return {"fields": result}
    return result


def hibob_api_call(
    hibob_token: str, endpoint: str, body: dict = {}, method: str = "POST"
) -> dict:
    """Helper to call the HiBob API with proper headers, supporting GET and POST."""
    url = f"https://api.hibob.com/v1/{endpoint}"

    headers = {
        "authorization": f"Basic {hibob_token}",
        "content-type": "application/json",
    }

    with httpx.Client() as client:
        if method == "GET":
            response = client.get(url, headers=headers)
        elif method == "POST":
            response = client.post(url, json=body, headers=headers)
        elif method == "PUT":
            response = client.put(url, json=body, headers=headers)
        elif method == "DELETE":
            response = client.delete(url, headers=headers)
        response.raise_for_status()
        return response.json()


def get_hibob_token() -> str:
    headers = get_http_headers()
    token = headers.get("hibob-token", "") if headers.get("hibob-token") else ""
    if not token:
        raise ValueError("HIBOB_API_TOKEN is not set")
    return token
