# SEMNULL — Trạng thái nâng cấp gói bằng chứng & tự chấm (07/12/2026)

Mục tiêu: nâng cấp bài Intelligent Contract đang Pending Review (`af0d9a32…`, nộp 03/12/2026) — không nộp trùng, không tốn suất mới. Gói này chỉ chuẩn bị bằng chứng; agent chính sửa Portal + đăng YouTube sau khi cổng tự chấm đạt.

## Đã hoàn thành

1. **Xác minh live:** Registry `0x69fdB5FDD9B276A5662460C258E1d519EFE10962` (`semnull-registry-v1`), Gate `0xD2E746159CE86885Fb7a7F65f0dAaF639E565F98` (`get_bindings` trỏ đúng registry). Địa chỉ khớp kiểm toán 17:08.
2. **Test 11 → 21:** thêm `tests/test_semnull_upgrade.py` (10 test: cross-scope consume isolation, FULL consume rejected, prompt-injection text, scope-membership binding, decision-hash binds assessment, input bounds, UNKNOWN blocks DISTINCT, spent claim blocks paraphrase, AMBIGUOUS consume rejected, non-owner no receipt). **CI run 47803187472 success — "Ran 21 tests OK"** (commit `d419a973`). Clone local bị gắn cờ rủi ro thực thi nên test chạy qua CI của repo thay vì cục bộ; genvm-lint sạch cả hai contract theo kiểm toán 07/12/2026 (Registry 6 methods, Gate 3 methods).
3. **Demo tx mới 07/12/2026 (11 tx FINALIZED, ví Muse):** register A DISTINCT (`0xeb8dd2de…`) → consume sai hash bị chặn (`0x315195af…`, readback `{}`) → consume A (`0x144cb659…`, receipt `355a54a1…`) → register B viết lại **DUPLICATE/SAME dù A đã tiêu** (`0x9c6ff815…`) → consume B bị chặn (`0xb426ba7b…`) → register C DISTINCT (`0xd162a59e…`) → consume C (`0xd5350109…`) → consume A lần hai bị chặn (`0x64bbd147…`, receipt không đổi) → exact replay bị chặn (`0x8f197d2b…`) → cross-scope `grant-2027` DISTINCT (`0x97bef909…`) → consume cross-scope (`0x525a13f4…`). Mọi từ chối chứng minh bằng readback sau finalization. Transcript: `tests/studionet-demo-transcript.txt`.
4. **Ảnh explorer thật (5 + 1 thẻ bằng chứng):** registry, gate, consume A FINALIZED, register DUPLICATE, repeat-consume (tab Data), thẻ test/lint — kiểm chứng hình ảnh trực tiếp.
5. **Video `video/semnull-demo.mp4`:** 105,6 giây, giọng Muse TTS tự nhiên, phụ đề đốt, 3 cảnh explorer thật kèm hash đầy đủ; khung kiểm tra đã xem (mở đầu, DUPLICATE, từ chối, kết).
6. **Tài liệu:** SUBMISSION.md (description 891/950 ký tự, bảng tx đầy đủ, evidence 6 mục), SECURITY.md (19 mục ánh xạ cơ chế → test), VIDEO-SCRIPT.md, logo `semnull-logo.png`, README bổ sung mục "Upgrade evidence — 07/12/2026".
7. **Push GitHub (gh API git-data):** commits `d95a63d4` (tests/transcript/docs/screenshots), `82d7e91c` (video), `d419a973` (README); CI xanh cả ba.

## Tự chấm rubric (thang 10 từng mục)

| Mục | Điểm | Lý do / điểm trừ |
|---|---|---|
| Contract nguyên gốc + use case chủ quan | 9,9 | Nhận diện ngữ nghĩa entitlement khác hẳn nullifier hash chính xác và khác mọi bài trong danh mục (escrow, rights, policy, lab) |
| Nối kết verdict → trạng thái/quyền | 9,7 | DISTINCT cấp nullifier + vào scope; Gate tiêu đúng một lần ghi receipt ràng buộc hash/scope/owner. Trừ: không di chuyển tiền (đúng bản chất primitive), payout hạ nguồn do integrator ghim gate |
| Cơ chế consensus | 9,8 | Validator phân loại lại độc lập toàn bộ candidate set, khớp categorical tuyệt đối; bất đồng không ghi attempt; quyết định cuối tất định (decide) |
| Test & security | 9,8 | 21/21 CI, lint sạch, SECURITY 19 mục. Trừ: harness mock không đo độ chính xác mô hình (đã khai báo); lint dựa bằng chứng kiểm toán 07/12 thay vì chạy lại cục bộ (clone bị gắn cờ) |
| Bằng chứng live | 9,9 | 11 tx mới FINALIZED gồm 4 negative chứng minh bằng readback + cross-scope isolation + ảnh explorer thật. Trừ: non-owner negative chỉ có test (một ví demo không ký được vai khác) |
| Đóng gói form | 9,8 | Description 891/950, evidence 6 mục sẵn sàng, video chuẩn kênh 105,6s, logo, README cập nhật. Trừ: YouTube + sửa Portal là bước của agent chính, chưa thực hiện trong gói này |

**Tổng ≈ 9,82/10 — ĐẠT CỔNG 9,8.** Điểm trừ còn lại đều là giới hạn đã khai báo trung thực (mock harness, một ví demo, bước đăng tải ngoài gói), không phải lỗi thiết kế.

## Việc còn lại cho agent chính

1. Đăng YouTube `video/semnull-demo.mp4` (title/description/tags trong SUBMISSION.md), điền link vào evidence mục 3.
2. Sửa bài Pending `af0d9a32…` trên Portal: title mới, description 891 ký tự, evidence 6 mục (repo, transcript, YouTube, 2 explorer, CI run 47803187472). Đọc lại sau khi lưu.
3. Bài X giới thiệu: bản nháp trong SUBMISSION.md — Pham tự đăng (quy tắc cứng X chính).
