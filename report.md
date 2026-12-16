# Postfiatd VaultDeposit Safety Assessment

Pinned upstream: postfiatorg/postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. All file:line citations verified in a local checkout of that commit.

## Source inventory
- `src/xrpld/app/tx/detail/VaultDeposit.cpp` L37-L50 preflight: zero VaultID temMALFORMED; non-positive amount temBAD_AMOUNT.
- VaultDeposit.cpp L52-L149 preclaim: vault missing tecNO_ENTRY; wrong asset tecWRONG_ASSET; canTransfer gate; shares==asset / missing issuance / locked issuance tefINTERNAL; frozen asset tecFROZEN (Issue) or tecLOCKED (MPT); frozen shares tecLOCKED; private vault non-owner needs domain credentials (expired suppressed) else tecNO_AUTH; requireAuth; insufficient funds tecINSUFFICIENT_FUNDS.
- VaultDeposit.cpp L151-L311 doApply: share MPToken authorization (private domain enforce, else auto-authorize), assetsToSharesDeposit, zero shares tecPRECISION_LOSS, round-trip assets never exceed offered, overflow tecPATH_DRY, AssetsTotal/Available += deposited, AssetsMaximum (non-zero) tecLIMIT_EXCEEDED, fee-waived transfers both ways.

## Findings
- F1 (medium): private-vault deposit authorization is domain-credential based; pseudo-issuer cannot grant explicit auth.
- F2 (low): tiny deposits into appreciated vaults can round to zero shares (tecPRECISION_LOSS) — no silent asset loss.
- F3 (low): AssetsMaximum checked after totals update; failure reverts whole tx.
- F4 (info): overflow in share math returns tecPATH_DRY, not crash.

## Claim-to-evidence index
- Preflight: [source-derived] VaultDeposit.cpp#L37-L50; cases zero-vault-id, amount-zero, preflight-ok.
- Gates: [source-derived] VaultDeposit.cpp#L52-L149; cases vault-missing, wrong-asset, non-transferable, frozen-issue, locked-mpt, frozen-shares, private-no-domain, private-owner-ok, insufficient-funds, deposit-ok.
- Share math: [modelled] VaultDeposit.cpp#L214-L256; cases first-deposit-1to1, shares-pro-rata, shares-precision-loss.
- Maximum: [source-derived] VaultDeposit.cpp#L262-L268; cases assets-maximum-exceeded, assets-maximum-zero-unlimited.
- Account deletion interaction: [source-derived] gone vault tecNO_ENTRY; case account-deletion-vault-gone. [unsupported] live deleted-vault state.
- Resource exhaustion: [modelled] fee-bounded deposit count; cases resource-exhaustion-1000-deposits, resource-exhaustion-fee-bound. [unsupported] live load test.
- Manifest integrity: [modelled] cases manifest-report.md, manifest-README.md, manifest-tamper-detected with full SHA-256 digests.

## Reproduction
`bash run_all.sh` verifies `evidence/SHA256SUMS` before regeneration, runs `harness/vaultdeposit.py`, prints `harness=PASS`, regenerates and re-verifies the manifest. CI runs the same plus a tamper-abort job.
