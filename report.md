# Postfiatd DID document lifecycle safety assessment

Pinned upstream: postfiatorg/postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. All file:line citations are at this commit, verified in a local checkout of the pinned commit.

Labels: [source-derived] = read directly from pinned source; [modelled] = deterministic harness model of that source, not a live node run; [unsupported] = not established by this pack.

## Source inventory [source-derived]
- `src/xrpld/app/tx/detail/DID.cpp#L45-L70` DIDSet preflight: no fields or all-empty temEMPTY_DID; URI/document/data length bounds temMALFORMED.
- `DID.cpp#L72-L110` addSLE: reserve check tecINSUFFICIENT_RESERVE, owner-directory insert tecDIR_FULL, owner count increment.
- `DID.cpp#L112-L165` DIDSet doApply: update existing (empty string clears a field), result empty tecEMPTY_DID; create new, fixEmptyDID amendment gates empty creation tecEMPTY_DID.
- `DID.cpp#L166-L216` DIDDelete: preflight always succeeds; missing tecNO_ENTRY; directory removal failure tefBAD_LEDGER; owner count decrement and erase.

## Harness cases [modelled]
Deterministic model in `harness/did.py`, unedited output in `evidence/harness.log`, fresh-clone transcript in `evidence/transcript.txt`. 20 cases:
create-uri, update-doc, update-clear-uri, update-clear-all-empty, delete, delete-missing, create-empty-no-fields, create-all-empty-strings, create-oversize-uri, create-oversize-doc, create-oversize-data, create-insufficient-reserve, create-data-only, recreate-after-delete, amendment-fix-empty-did-off, amendment-gating-modelled, account-deletion-interaction-modelled, resource-exhaustion-10000-dids, shrunk-manifest, manifest-tamper (full SHA-256 digests printed).

## Findings
1. **MEDIUM** [source-derived] Empty-DID semantics changed by amendment: fixEmptyDID gates empty creation, and clearing the last field on update is tecEMPTY_DID — clients must use DIDDelete to remove, not blank fields. Remediation: wallet UX should map "clear all" to delete.
2. **MEDIUM** [modelled] DID contents are public and bounded but unvalidated beyond length: URI/document/data are opaque blobs. Remediation: resolvers must validate document structure and signatures off-ledger; never trust on-ledger bytes alone.
3. **LOW** [source-derived] One DID per account, reserve-priced, owner-count tracked. Remediation: none.
4. **LOW** [modelled] Delete is idempotent-unsafe: second delete tecNO_ENTRY. Remediation: check existence first.
5. **INFO** [unsupported] Live fixEmptyDID activation and DID resolution behaviour are not measured here.

## Claim-to-evidence index
- Create/update: [source-derived] DID.cpp#L45-L165; cases create-uri, update-doc, update-clear-uri, update-clear-all-empty, create-data-only, recreate-after-delete.
- Empty/bounds: [source-derived] DID.cpp#L45-L70; cases create-empty-no-fields, create-all-empty-strings, create-oversize-uri, create-oversize-doc, create-oversize-data.
- Reserve/delete: [source-derived] DID.cpp#L72-L110, L166-L216; cases create-insufficient-reserve, delete, delete-missing.
- Amendments: [source-derived] DID.cpp#L155-L162; cases amendment-fix-empty-did-off, amendment-gating-modelled.
- Account deletion: [modelled] case account-deletion-interaction-modelled.
- Resource exhaustion: [modelled] case resource-exhaustion-10000-dids.
- Manifest guards: [modelled] cases shrunk-manifest, manifest-tamper, full digests in evidence/harness.log.

## Reproduction
`git clone <repo> && cd <repo> && sha256sum -c evidence/SHA256SUMS && bash run_all.sh; echo exit=$?` — see `evidence/transcript.txt`. CI verifies the committed manifest before regeneration. Exit 0, `harness=PASS`.
