# SEMNULL — Video Script (90–150s, channel standard "Mạnh huy" @Huymtc202)

Hook → design → real explorer demo with full tx hashes → verification → honest scope → close. English narration via Muse TTS (natural voice, Pham-approved 07/12/2026), burned subtitles, logo opening frame. Explorer screenshots are real Studio Explorer captures from the 07/12/2026 demo run.

| Time | On screen | Narration (EN) |
|---|---|---|
| 0:00–0:08 | Logo frame: SEMNULL + "Reworded double-claims, caught on-chain" | "SEMNULL. The same claim, reworded, should never pay twice. Two GenLayer contracts make sure it cannot." |
| 0:08–0:25 | Problem frame: exact-hash nullifier vs reworded text | "Exact-hash nullifiers only catch identical text. Change a few words and the same entitlement looks brand new. SEMNULL judges meaning, not spelling." |
| 0:25–0:45 | Design frame: Registry scope → SAME/DISTINCT/UNKNOWN labels → nullifier → Gate consume-once | "A registry scopes claims by owner, namespace, subject and kind. Validators label each new claim SAME, DISTINCT or UNKNOWN against everything already in the scope. Only DISTINCT claims receive a nullifier, and a pinned gate consumes it exactly once." |
| 0:45–1:05 | Explorer: consume A tx FINALIZED + full hash overlay | "Live on Studionet: a 500 USDC milestone claim is registered DISTINCT and consumed. The gate writes a one-time receipt binding the claim, scope and decision hash." |
| 1:05–1:25 | Explorer: register B tx + DUPLICATE verdict overlay | "Now the same entitlement, reworded. Validators label it SAME. Verdict: DUPLICATE. No nullifier is issued — even though the original claim was already spent." |
| 1:25–1:45 | Explorer: repeat-consume tx rejected + wrong-hash note | "Spending the nullifier twice is rejected on-chain. A wrong decision hash is rejected too. The receipt count never moves." |
| 1:45–2:05 | Verification frame: 21/21 tests, genvm-lint clean, cross-scope note | "Verification: twenty-one tests pass, both contracts lint clean. The same text under a different subject is a different scope, and consumes independently. Isolation and blocking, both proven live." |
| 2:05–2:20 | Honest scope frame | "Honest scope: testnet demonstration, not audited. Identity is judged over at most twelve scope members, and uncertainty blocks rather than pays." |
| 2:20–2:30 | Logo close frame | "SEMNULL: one entitlement, one nullifier, one consumption. Full transaction trail in the repository." |

Production notes:
- Show full 64-hex tx hashes on demo scenes (no truncation).
- Check frames at: opening logo, DUPLICATE verdict scene, repeat-consume rejection scene, closing frame.
- YouTube title/description/tags: see SUBMISSION.md.
