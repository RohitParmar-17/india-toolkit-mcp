# India Toolkit MCP

<!-- mcp-name: io.github.RohitParmar-17/india-toolkit -->

Exact India calculators and validators for AI assistants. LLMs are unreliable at arithmetic;
these tools compute with exact decimals so the answers can be trusted.

No login, no API keys, no stored data. Every tool is read-only and stateless.

| Tool | What it does |
| --- | --- |
| `gst_calculate` | Add or extract GST; CGST+SGST or IGST split |
| `income_tax` | Old vs new regime, rebate, surcharge with marginal relief, cess (FY 2025-26 / 2026-27) |
| `emi_calculate` | Loan EMI, total interest, year-by-year summary |
| `sip_calculate` | SIP future value, optional yearly step-up |
| `fd_calculate` | Fixed deposit maturity (monthly/quarterly/half-yearly/yearly compounding) |
| `ppf_calculate` | PPF maturity |
| `amount_in_words` | "One Lakh Twenty-Three Thousand ... Only" and ₹1,23,456.00 grouping |
| `validate_id` | PAN, GSTIN (with checksum), IFSC, PIN code: format check, offline |

## Example prompts

- "Compare my tax under old and new regime for ₹18 lakh salary with ₹1.5 lakh in 80C."
- "What is the EMI on a ₹50 lakh home loan at 8.75% for 20 years, and how much interest do I pay?"
- "Is GSTIN 27AAPFU0939F1ZV valid, and which state is it from?"
- "I invest ₹15,000 a month in a SIP for 12 years at 12%, stepping up 10% a year. What do I end up with?"

## Install

Requires [uv](https://docs.astral.sh/uv/). No API keys needed.

Claude Desktop (`claude_desktop_config.json`):

```json
{ "mcpServers": { "india-toolkit": { "command": "uvx", "args": ["india-toolkit-mcp"] } } }
```

Claude Code:

```bash
claude mcp add india-toolkit -- uvx india-toolkit-mcp
```

## Run as a hosted server

```bash
MCP_TRANSPORT=http PORT=8000 uv run india-toolkit    # endpoint: http://host:8000/mcp
docker build -t india-toolkit . && docker run -p 8000:8000 india-toolkit
```

Stateless streamable HTTP with JSON responses; no auth because there is no user data.

## Accuracy and limits

- Tax rules live in [tax.py](src/india_toolkit/tax.py) (FY 2025-26 and 2026-27, resident
  individual, salary/ordinary income). Excluded: capital gains, non-residents, HUF/firms, AMT,
  rounding to the nearest ₹10. Update the tables when a Budget changes them.
- Results are estimates, not tax, legal or financial advice.
- `validate_id` checks format and checksum only; it cannot confirm a number was issued.
  Aadhaar is intentionally unsupported.
- SIP/FD/PPF state their assumptions in the output; returns are not guaranteed.

## Privacy and support

See [PRIVACY.md](PRIVACY.md). Bugs and questions: [GitHub Issues](https://github.com/RohitParmar-17/india-toolkit-mcp/issues).

## Development

```bash
uv sync
uv run pytest
uv run ruff check . && uv run ruff format --check .
```
