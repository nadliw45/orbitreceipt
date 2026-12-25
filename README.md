# OrbitReceipt

Agents can get paid on Stellar now. Proving what a payment was for is the
part that still relies on screenshots and trust.

OrbitReceipt ties a payment to the work behind it. The seller writes a
small receipt: the service, the amount, both accounts, and the SHA-256 of
the deliverable. The buyer pays on Stellar with the hash of that receipt in
the transaction memo. After that, anyone can fetch the transaction from
Horizon and check the receipt against reality. If somebody edits the
receipt later, the hash stops matching and the check fails.

No server sits in the middle. Horizon is the only witness you need.

## Who it is for

Freelancers and agent operators selling small digital jobs: translation
review, data cleanup, a generated report, an API call. The buyer gets proof
of exactly what was delivered and paid for. The seller gets a payment
record that cannot quietly be rewritten.

## How to run

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m unittest -v
.venv/bin/python orbitreceipt.py demo --out .
```

The demo creates two fresh testnet accounts, funds them with Friendbot,
pays 0.1 testnet XLM from buyer to seller with the receipt hash in the
memo, then verifies the transaction through Horizon. It writes
`receipt.json` and `proof.json`. Testnet secrets land in `.env.local`,
which is gitignored. They control testnet accounts only and are worth
nothing, but they still never belong in a repo.

To re-check the demo transaction later, without paying again:

```sh
.venv/bin/python orbitreceipt.py verify \
  --tx d017399a76833a4bf1d11ed75e11c5e938cc942612bbba798162a482f379dd04 \
  --receipt receipt.json
```

## On-chain evidence (Stellar testnet)

- Transaction: `d017399a76833a4bf1d11ed75e11c5e938cc942612bbba798162a482f379dd04`
- Ledger 6436024, 2026-12-25T13:02:59Z
- Seller `GCXR6BIX73YHRNYVC6W5FBWZAZEEQIRDBEJXFBEO3KKIFYFYVTKNSHRV`
- Buyer `GBV7LI3QJPX3OSEJLYNC5ROLLAPHAZDFZVKP7VYKIPNFGBKDAJTOKRZK`
- All five checks pass: transaction successful, memo equals the receipt
  hash, destination and amount match, asset is native XLM.

One detail worth knowing: Horizon returns hash memos base64-encoded, not
hex. The verifier handles both, and a test pins that behavior down.

## What is not done yet

This is a working core, not a product. There is no wallet UI, no mainnet
mode, and no escrow. A buyer who never pays is still a buyer who never
pays. What exists today is the part that was missing: a receipt a third
party can verify without asking either side for permission.

## License

MIT.
