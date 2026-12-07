# SEMNULL — Intelligent Contract Submission Package (UPGRADE of Pending submission af0d9a32…, 07/12/2026)

> Upgrade package for the existing Pending Review submission (submitted 03/12/2026, Builder Intelligent Contracts). This staging folder prepares the replacement title, description and evidence; Portal is edited only by the main agent after the self-score gate passes.

## Form fields (GenLayer Builder — Intelligent Contract)

- **Category:** Builder — Intelligent Contract
- **Title:** SEMNULL — Semantic Nullifier Registry with One-Time Consumption Gate
- **Submitter:** bearcrypto2021 (participant #265)
- **GitHub:** https://github.com/bearbaba/SEMNULL
- **Contracts (Studionet, verified live 07/12/2026):**
  - SemanticNullifierRegistry: `0x69fdB5FDD9B276A5662460C258E1d519EFE10962` — https://explorer-studio.genlayer.com/address/0x69fdB5FDD9B276A5662460C258E1d519EFE10962
  - NullifierConsumptionGate: `0xD2E746159CE86885Fb7a7F65f0dAaF639E565F98` — https://explorer-studio.genlayer.com/address/0xD2E746159CE86885Fb7a7F65f0dAaF639E565F98

### Description (≤950 characters)

SEMNULL is an original GenLayer Intelligent Contract pair that stops the same entitlement from being claimed twice under different wording. A SemanticNullifierRegistry scopes claims by owner, namespace, subject and kind; validator LLMs independently label each new claim SAME, DISTINCT or UNKNOWN against every claim already in the scope, and deterministic rules turn those labels into DISTINCT, DUPLICATE, AMBIGUOUS or FULL. Only DISTINCT claims receive a nullifier, and a pinned NullifierConsumptionGate consumes each nullifier exactly once after re-verifying the decision hash, scope binding and owner. Verified on Studionet: 21/21 tests, genvm-lint clean; live demo 07/12/2026 — a reworded claim was judged DUPLICATE even after the original was consumed, repeat and wrong-hash consumption were rejected on-chain, and a cross-scope claim consumed independently. Testnet only; not audited.

### How it works

1. **Register a claim.** The owner calls `register(namespace, subject, kind, text)` on the Registry. The scope key binds owner + namespace + subject + kind; the claim id binds the scope key to the exact text. An exact replay raises before any consensus call.
2. **Consensus identity check.** Each validator independently labels the new claim SAME, DISTINCT or UNKNOWN against every claim already in the scope and judges eligibility; validators must reproduce the leader's exact answer. Deterministic rules map labels to DISTINCT (nullifier issued, claim joins the scope), DUPLICATE (any SAME), AMBIGUOUS (ineligible or any UNKNOWN) or FULL (12 members reached).
3. **Consume once.** The owner calls `consume(claim_id, decision_hash)` on the Gate. The Gate re-verifies the pinned registry version, recomputes the decision digest over the full record, re-derives scope and claim bindings, checks scope membership and owner, then writes a one-time receipt. Any second consumption raises "already consumed".
4. **Verify final state.** `get_claim`, `get_scope` and `get_consumption` read back the verdict, scope membership and receipt for independent verification.

### Demo evidence — fresh Studionet tx set 07/12/2026 (Muse wallet 0x5ca25dEE4373049BC99767Ea64644FC97a2b9CF0)

Scope: namespace `semnull-demo-20261207`, kind `milestone-payment`, subject `grant-2026` (cross-scope: `grant-2027`). Claim A = "Payment of 500 USDC for completing milestone 2 of the data pipeline project" (`b24ddb60…e417`); B = reworded same entitlement (`bf1271ad…9d44d`); C = milestone 3, 750 USDC (`4f2699df…378`).

| Step | Result | Tx hash |
|---|---|---|
| Register A | DISTINCT — nullifier issued, decision `4eb4767c…3e32` | `0xeb8dd2de1f757f5cbb1ed337f0dfdf4bece0d78b2efabe1d1632c4a246b7763c` |
| Consume A, wrong decision hash | Rejected — `get_consumption` still `{}` | `0x315195afb51ecef13187ab74b4fc56cae9f8e8614b92af7c1f195f1311c77410` |
| Consume A | Receipt `355a54a1…3906` | `0x144cb6590d08d01c6d321140c5bd7917fa2e9018142bde428dd9a56f02e55cd0` |
| Register B (reworded) | DUPLICATE — label SAME vs spent claim A, nullifier empty | `0x9c6ff815a1043c09e043495a3e841ebb71df3b987aeed363e3e1142e0df0be6c` |
| Consume B | Rejected — `get_consumption` still `{}` | `0xb426ba7b3ddf68a2b32d8d0675e0b85c1e1f410b8a851c308294eb9c7fe9160e` |
| Register C | DISTINCT — label DISTINCT vs A | `0xd162a59e64073663308150c61d35eb649f413fcb7618b4b3ceaa338a5307c340` |
| Consume C | Receipt `98d42e6f…0857` | `0xd53501092fb07d1caf9f021e219d4a0bc5b63bede3cb29dc3b73f0772b997fbd` |
| Consume A again | Rejected — receipt `355a54a1…3906` unchanged | `0x64bbd147f08f041f06c5d43a7594bde7d4135939d684868a3941e86cf7f0d965` |
| Exact replay of A | Rejected — scope still `[A, C]` | `0x8f197d2b8db19db6b00f77dfd372df47fc1f2182928c4b39a1d6c882faac94ff` |
| Register A text, subject `grant-2027` | DISTINCT — empty candidate set, new scope `21297349…7c6` | `0x97bef9092aed9e881b613b37c95d442f4384779f531475df0534f709dfd6cde9` |
| Consume cross-scope claim | Receipt `bc89f375…499c` | `0x525a13f48c316cc09b02420a0420e3a84c6c2be44c76430b41734b2091c30d8e` |

Final readbacks: `get_scope(grant-2026) = [A, C]`; `get_scope(grant-2027) = [cross-scope]`; B status DUPLICATE with `candidate_ids=[A]`; consumptions present exactly for A, C and the cross-scope claim. Rejections are proven by state readback after finalization, not by receipt flags alone.

Explorer per tx: `https://explorer-studio.genlayer.com/tx/<tx hash>`. Full transcript: `tests/studionet-demo-transcript.txt`.

### Testing & security summary

- **21/21 tests** (`python -m unittest discover -s tests -v`): 11 original state-machine tests + 10 upgrade tests added 07/12/2026 covering cross-scope consume isolation, FULL-scope consumption rejection, prompt-injection claim text, scope-membership binding, decision-hash binding over the assessment, input bounds, UNKNOWN-label blocking, spent-claim candidate memory, AMBIGUOUS consumption and non-owner consumption. CI run 47803187472 success (commit `d419a973`).
- `genvm-lint check` clean on both contracts (verified 07/12/2026): SemanticNullifierRegistry 6 methods (5 view, 1 write), NullifierConsumptionGate 3 methods (2 view, 1 write).
- SECURITY.md maps 19 checklist items to code mechanisms and proving tests.
- Honest scope: Studionet/testnet demonstration, not independently audited; identity judged over at most 12 scope members with fail-closed FULL; scopes are per-owner by design; no funds move inside the contracts — the state effect is scope membership plus the one-time consumption receipt downstream payout logic pins to.

### Evidence list for the Portal form (Contract form: Title + Description + Evidence)

1. GitHub repo: https://github.com/bearbaba/SEMNULL
2. Transcript (GitHub file): `tests/studionet-demo-transcript.txt` — full tx hashes + readbacks
3. YouTube demo video: <!-- YOUTUBE_LINK: added by main agent after upload -->
4. Explorer — Registry contract: https://explorer-studio.genlayer.com/address/0x69fdB5FDD9B276A5662460C258E1d519EFE10962
5. Explorer — Gate contract: https://explorer-studio.genlayer.com/address/0xD2E746159CE86885Fb7a7F65f0dAaF639E565F98
6. CI run: https://github.com/bearbaba/SEMNULL/actions/runs/47803187472 (21 tests OK, commit `d419a973`)

### Screenshot list (PNG in `screenshots/`)

1. `01-explorer-registry.png` — Registry contract page with register txs.
2. `02-explorer-gate.png` — Gate contract page with consume txs.
3. `03-explorer-consume-a.png` — first consumption tx FINALIZED.
4. `04-explorer-register-duplicate.png` — reworded claim register tx (DUPLICATE verdict).
5. `05-explorer-repeat-consume.png` — repeat consumption tx (rejected).
6. `06-test-evidence.png` — test run + genvm-lint output.

### YouTube package

- **Title:** SEMNULL — GenLayer Contracts That Catch Reworded Double-Claims
- **Description:** Two composable Intelligent Contracts stop the same entitlement from being claimed twice under different wording. Validators label each new claim SAME, DISTINCT or UNKNOWN against the claims already in its scope; only DISTINCT claims receive a nullifier, and a pinned gate consumes each nullifier exactly once. Live Studionet demo: a reworded claim is judged DUPLICATE even after the original was spent, repeat consumption is rejected on-chain, and a cross-scope claim consumes independently. Full tx trail in the repo. Testnet demonstration; not audited. Repo: https://github.com/bearbaba/SEMNULL
- **Tags:** GenLayer, Intelligent Contract, semantic nullifier, double-claim prevention, validator consensus, Studionet
- **Thumbnail:** `semnull-logo.png` + opening video frame.

### X draft (for Pham to post himself; Muse does not post to @Bearcrypto2021)

SEMNULL: exact-hash nullifiers miss reworded double-claims. Two GenLayer Intelligent Contracts fix that — validators judge semantic identity of each new claim against its scope, only DISTINCT claims get a nullifier, and a pinned gate consumes it exactly once. Live on Studionet: reworded claim judged DUPLICATE after the original was already spent; repeat consumption rejected on-chain. Testnet demo, not audited. Repo: github.com/bearbaba/SEMNULL #GenLayer #IntelligentContracts

## Portal upgrade status

- Existing submission `af0d9a32…` (03/12/2026, Pending Review) is upgraded in place — no duplicate submission, no new Contract slot consumed.
- This package does not edit Portal, upload YouTube, or post to X. Main agent applies the form update after the ≥9.8 self-score gate is verified (see STATUS.md).
