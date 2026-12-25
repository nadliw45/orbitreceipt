# How to run this project

- Setup: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`
- Tests: `.venv/bin/python -m unittest -v` (5 tests, no network needed)
- Demo: `.venv/bin/python orbitreceipt.py demo --out .` (Stellar testnet,
  creates and funds fresh accounts, writes receipt.json and proof.json)
- Verify only: `.venv/bin/python orbitreceipt.py verify --tx <hash> --receipt receipt.json`
- No environment variables are required. `.env.local` is written by the
  demo and holds testnet secrets; never commit it.
