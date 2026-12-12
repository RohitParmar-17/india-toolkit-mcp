# India Toolkit MCP: Spec

Stateless, no-login MCP (design 1) offering exact India calculators and validators.

## Goals
- Correct, deterministic answers where LLMs guess (tax, GST, EMI, checksums).
- Connect-and-use: no keys, no accounts, no stored data. Public hosted endpoint + local stdio.
- Compact outputs; clear errors; read-only annotations on every tool.

## Non-goals
Capital-gains tax, TDS, GST filing, any user accounts/storage, Aadhaar validation.

## Tools (M1, done)
gst_calculate, income_tax, emi_calculate, sip_calculate, fd_calculate, ppf_calculate,
amount_in_words, validate_id (pan, gstin, ifsc, pincode).

## Milestones
- **M1 (done):** the tools above, tests with hand-computed references, stdio + stateless HTTP, Dockerfile.
- **M2:** lookups (IFSC to bank/branch, PIN to post office) via a public API with caching and
  graceful failure; Indian holidays + business-day math (needs a verified data source);
  HRA exemption, TDS on salary; capital-gains basics.
- **M3:** deploy to Cloud Run in `asia-south1` (`--allow-unauthenticated`, min-instances 0),
  per-IP rate limiting.
- **M4:** README/privacy policy/support contact, MCP Registry (`server.json`), PyPI, Connectors Directory.

## Rules
- Exact decimal math; round half-up to paise at output.
- Tax data is versioned in code with the FY it covers; every change is tested.
- No logging of inputs. No outbound calls in M1 (all offline).
