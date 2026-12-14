# Postfiatd DID lifecycle and authorization assessment

Pinned upstream: postfiatorg/postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.

## Source inventory [source]
- `src/xrpld/app/tx/detail/DID.cpp#L48-L55` DIDSet preflight rejects a set with no URI/DIDDocument/Data field, and one where all present fields are empty, as `temEMPTY_DID`.
- `src/xrpld/app/tx/detail/DID.cpp#L63-L66` any field over its length limit returns `temMALFORMED`.
- `include/xrpl/protocol/Protocol.h#L226` `maxDIDDocumentLength = 256`; `#L229` `maxDIDURILength = 256`; `#L232` `maxDIDAttestationLength = 256`.
- `src/xrpld/app/tx/detail/DID.cpp#L81-L88` new-object creation checks reserve availability, returning `tecINSUFFICIENT_RESERVE` when balance is below reserve.
- `src/xrpld/app/tx/detail/DID.cpp#L128-L136` update path clears/sets fields and returns `tecEMPTY_DID` if no field remains.
- `src/xrpld/app/tx/detail/DID.cpp#L176` delete of a missing entry returns `tecNO_ENTRY`; delete adjusts owner count by -1 (`adjustOwnerCount(view, sleOwner, -1, j)`).

## Harness cases [modelled]
Deterministic model in `harness/did.py`, unedited output in `evidence/harness.log`:
valid-set ACCEPT, empty-set REJECT temEMPTY_DID, oversize-uri (257 > 256) REJECT temMALFORMED, unauthorized-set REJECT, owner-delete ACCEPT, unauthorized-delete REJECT, shrunk-manifest ABORT, manifest-tamper ABORT with full SHA-256 digests.

## Findings
1. **MEDIUM** [modelled] A DID object is owner-controlled only: unauthorized set/delete are rejected in the model, but any relying party resolving the URI/document must authenticate the ledger account itself, not the URI string, or a look-alike URI can impersonate. Remediation: bind resolution to the account ID and verify the on-ledger object.
2. **LOW** [source] Empty and oversize DID payloads are rejected at preflight (`temEMPTY_DID`/`temMALFORMED`, 256-byte caps), bounding ledger bloat per object. Remediation: none; keep caps.
3. **LOW** [modelled] Clearing all fields via update yields `tecEMPTY_DID` rather than deleting the object, so clients must use DIDDelete to release reserve. Remediation: document the delete-to-release-reserve path in client libraries.

## Claim-to-evidence index
- Empty-set rejection: [source] DID.cpp#L48-L55; harness case=empty-set.
- 256-byte caps: [source] Protocol.h#L226/#L229/#L232; harness case=oversize-uri.
- Reserve check on create: [source] DID.cpp#L81-L88; not modelled (no balance in harness) — [unsupported] in harness, source only.
- Owner-only set/delete: [modelled] harness cases unauthorized-set/unauthorized-delete; on-ledger enforcement is account-signed transaction submission.
- Manifest guards: harness cases shrunk-manifest and manifest-tamper, full digests in evidence/harness.log.

## Reproduction
`bash run_all.sh` — verifies committed `evidence/SHA256SUMS` before regeneration, runs harness, regenerates and re-verifies manifest. Exit 0, `harness=PASS`.
