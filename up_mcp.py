from upbankapi import Client, NotAuthorizedException
from typing import Any, Optional
from datetime import datetime, timedelta
from mcp.server.fastmcp import FastMCP
import os

mcp = FastMCP("up-bank")

UP_TOKEN = os.getenv("UP_TOKEN")


def _get_client() -> Client:
    return Client(token=UP_TOKEN)


@mcp.tool()
def get_user_id() -> str:
    """Ping the UP API to verify authentication."""
    client = _get_client()
    try:
        user_id = client.ping()
        return f"Authorized: {user_id}"
    except NotAuthorizedException:
        return "The token is invalid"


@mcp.tool()
def get_accounts() -> list[dict[str, Any]]:
    """Get all accounts for the user."""
    client = _get_client()
    accounts = client.accounts()
    return [
        {"id": acc.id, "name": acc.name, "balance": acc.balance}
        for acc in accounts
    ]


@mcp.tool()
def get_account(id: str) -> str:
    """Get a specific account by ID.

    Args:
        id: The ID of the account to get.
    """
    client = _get_client()
    account = client.account(id)
    return str(account)


@mcp.tool()
def get_categories(parent_id: Optional[str] = None) -> list[dict[str, Any]]:
    """Get all categories or categories under a specific parent.

    Args:
        parent_id: Optional ID of the parent category to filter by.
    """
    client = _get_client()
    categories = client.categories(parent=parent_id)
    return [{"id": cat.id, "name": cat.name} for cat in categories]


@mcp.tool()
def get_category(category_id: str) -> str:
    """Get a specific category by ID.

    Args:
        category_id: The ID of the category to get.
    """
    client = _get_client()
    category = client.category(category_id)
    return str(category)


@mcp.tool()
def categorize_transaction(transaction_id: str, category_id: Optional[str] = None) -> bool:
    """Categorize a transaction.

    Args:
        transaction_id: The ID of the transaction to categorize.
        category_id: The category ID to assign, or None to remove categorization.
    """
    client = _get_client()
    return client.categorize(transaction_id, category_id)


@mcp.tool()
def get_tags() -> list[dict[str, Any]]:
    """Get all tags for the user."""
    client = _get_client()
    return [{"id": tag.id, "name": tag.name} for tag in client.tags()]


@mcp.tool()
def add_transaction_tags(transaction_id: str, tags: list[str]) -> bool:
    """Add tags to a transaction.

    Args:
        transaction_id: The ID of the transaction.
        tags: List of tag IDs to add.
    """
    client = _get_client()
    return client.add_tags(transaction_id, *tags)


@mcp.tool()
def remove_transaction_tags(transaction_id: str, tags: list[str]) -> bool:
    """Remove tags from a transaction.

    Args:
        transaction_id: The ID of the transaction.
        tags: List of tag IDs to remove.
    """
    client = _get_client()
    return client.remove_tags(transaction_id, *tags)


@mcp.tool()
def get_transaction(transaction_id: str) -> str:
    """Get a specific transaction by ID.

    Args:
        transaction_id: The ID of the transaction to get.
    """
    client = _get_client()
    transaction = client.transaction(transaction_id)
    return str(transaction)


@mcp.tool()
def get_transactions(
    account_id: Optional[str] = None,
    status: Optional[str] = None,
    since: Optional[str] = None,
    until: Optional[str] = None,
    category_id: Optional[str] = None,
    tag_id: Optional[str] = None,
    verbose: bool = False,
) -> list[dict[str, Any]]:
    """Get transactions with optional filters.

    Args:
        account_id: Optional account ID to filter by.
        status: Optional transaction status to filter by.
        since: Optional start date as ISO string (defaults to 7 days ago).
        until: Optional end date as ISO string.
        category_id: Optional category ID to filter by.
        tag_id: Optional tag ID to filter by.
        verbose: If True, include id, status, and created_at in results.
    """
    client = _get_client()

    since_dt = datetime.fromisoformat(since) if since else datetime.now() - timedelta(days=7)
    until_dt = datetime.fromisoformat(until) if until else None

    transactions = client.transactions(
        account=account_id,
        status=status,
        since=since_dt,
        until=until_dt,
        category=category_id,
        tag=tag_id,
    )

    result = []
    for tx in transactions:
        entry = {"description": tx.description, "amount": tx.amount}
        if verbose:
            entry.update({"id": tx.id, "status": tx.status, "created_at": str(tx.created_at)})
        result.append(entry)
    return result


@mcp.tool()
def get_webhooks() -> list[dict[str, Any]]:
    """Get all webhooks for the user."""
    client = _get_client()
    return [
        {"id": wh.id, "url": wh.url, "description": wh.description}
        for wh in client.webhooks()
    ]


if __name__ == "__main__":
    mcp.run(transport="stdio")
