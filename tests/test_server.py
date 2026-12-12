"""Through the MCP protocol: schemas, annotations and clean errors."""

import pytest
from mcp.shared.memory import create_connected_server_and_client_session

from india_toolkit.server import mcp


def connected():
    return create_connected_server_and_client_session(mcp._mcp_server)


async def call(client, tool_name, **args):
    res = await client.call_tool(tool_name, args)
    return res.isError, (res.content[0].text if res.isError else res.structuredContent)


async def test_all_tools_registered_read_only():
    async with connected() as c:
        tools = (await c.list_tools()).tools
    assert {t.name for t in tools} == {
        "gst_calculate", "income_tax", "emi_calculate", "sip_calculate",
        "fd_calculate", "ppf_calculate", "amount_in_words", "validate_id",
    }  # fmt: skip
    assert all(t.annotations.readOnlyHint and not t.annotations.openWorldHint for t in tools)


async def test_tool_calls_return_results():
    async with connected() as c:
        err, out = await call(c, "gst_calculate", amount=1000, rate_pct=18)
        assert not err and out["total"] == 1180.0
        err, out = await call(c, "income_tax", annual_income=15_00_000, regime="new")
        assert out["total_tax"] == 97_500
        err, out = await call(c, "income_tax", annual_income=30_00_000)
        assert out["better"] == "new"
        err, out = await call(c, "validate_id", kind="gstin", value="27AAPFU0939F1ZV")
        assert out["valid"] is True
        err, out = await call(c, "amount_in_words", amount=2_50_000)
        assert out["words"] == "Two Lakh Fifty Thousand Rupees Only"


@pytest.mark.parametrize(
    ("tool_name", "args"),
    [
        ("gst_calculate", {"amount": -5, "rate_pct": 18}),
        ("gst_calculate", {"amount": 5, "rate_pct": 180}),
        ("emi_calculate", {"loan_amount": 1e6, "annual_rate_pct": 8, "tenure_months": 0}),
        ("ppf_calculate", {"yearly_deposit": 2_00_000}),
        ("validate_id", {"kind": "aadhaar", "value": "1"}),
        ("amount_in_words", {"amount": 1e14}),
    ],
)
async def test_bad_input_is_an_error_not_a_crash(tool_name, args):
    async with connected() as c:
        err, msg = await call(c, tool_name, **args)
    assert err and "Traceback" not in msg
