# Remotion V4 — Codex Cloud Auto Installer

Bộ điều phối khôi phục đúng bản V4 offline (11 phần backup đã lưu riêng, 1,715,145,576 byte). Không chứa lại 1,72 GB dữ liệu trong ZIP này. Không tự tải npm/pip/model, không dùng API trả phí, không cần khóa AI. Khôi phục qua file nhị phân đã có quyền truy cập; không giả định shell Codex có quyền đọc Library.

## Cài một lệnh

1. Giải nén ZIP này vào thư mục dự án hoặc commit **chỉ** các file nhỏ của kit vào repository riêng tư. Với repo trống, có thể tạo nhánh main bằng README trước.
2. Dùng chức năng Library có quyền trong cuộc trò chuyện setup để đưa 11 file của `manifest.json` vào thư mục `parts/` cạnh install.sh (hoặc chuyển từ máy anh). Từng tên, dung lượng, SHA-256, ID/version đều được ghim. Không commit 11 phần này vào Git. Không dùng URL tải riêng tư giả định từ shell. Nếu không có Library trong Codex Cloud, cần chuyển file bằng một kênh được phép trước; kit không tự cấp quyền.
3. Chạy đúng một lệnh từ thư mục kit:

```bash
bash install.sh
```

Nếu parts nằm nơi khác: `bash install.sh install --parts /absolute/path/to/parts`.
Mặc định cài vào `$HOME/.remotion-v4`. Nếu cần một đường dẫn khác để publish, dùng `bash install.sh --root /absolute/path install --parts /absolute/path/to/parts` và dùng cùng --root cho mọi lệnh tiếp theo. Không ghi đè bản cài khác; nếu có lỗi trước khi hoàn tất, giữ nguyên bản cũ và chọn root mới nếu cần.

### Chế độ tiết kiệm

```bash
bash install.sh install --test quick
```

Quick test dựng một cảnh Three.js có giọng Hải Đăng, Whisper và cache 5 giây. **Không** thay thế bài test đủ 6 cảnh, Blender và 30s. Mặc định full test 30s gồm cả Blender, TTS/ASR, 900 frames 1080p30, 125 từ phụ đề, cache và MP4 cold/warm giống từng byte. Kết quả ghi `last-test.json` và `ready.json`. Script không báo READY nếu một kiểm tra bắt buộc lỗi. Lần chạy sau có cùng manifest và đã test thành công chỉ chạy preflight, bỏ giải nén và test lại. Cache scene có thể đã có từ lần test trước; report ghi số frame render thực tế, không gọi đó là cold scene nếu hit.

## Dùng trong Codex Cloud

- Chọn repo riêng tư, tải kit và chuyển parts có quyền vào môi trường setup.
- Install script: `bash install.sh` (chạy từ thư mục chứa kit). Nếu kit nằm trong subfolder, `bash remotion-v4-codex-auto-installer/install.sh`.
- Start skill: nội dung `CLOUD-START.md`. Không chạy benchmark lại mỗi task.
- Network: chỉ mở quyền cần thiết để chuyển backup; pipeline offline tự kiểm tra namespace/seccomp. Privacy Only me; không lưu token trong repo.
- Chỉ Save and publish khi READY; xác minh task mới bằng doctor, không mặc định đã mang theo mọi file/cache. Tài liệu: https://learn.chatgpt.com/docs/environments/cloud-environments
- Mỗi task có workspace riêng; cache phát sinh ở task không tự đồng bộ sang task khác. Dùng cùng task cho nhiều job hoặc lưu/publish lại cache quan trọng theo quyền/nền tảng. Sao lưu output; không coi Cloud là ổ đĩa vĩnh viễn.

## Sản xuất (không cần AI điều khiển từng bước)

```bash
bash install.sh doctor
bash install.sh render /absolute/path/story.json --out /absolute/path/output-01
bash install.sh batch /absolute/path/stories --out /absolute/path/batch-01
bash install.sh test --mode full
```

Input JSON chuẩn openframe-story tương thích V4, xem smoke-story.json và demo trong installed/openframe-production-pro-v3/tests/offline-30s.json. Mỗi job tối đa 600 giây/300 cảnh. Batch chạy tuần tự để hạn chế RAM, reuse audio/ASR/scene cache, xuất report và lỗi từng job; dùng output mới. Lock ngăn các lệnh của kit đụng cache cùng lúc. Không tự xóa source/parts/cache. Render dùng --no-progress để stream-copy, nên mặc định không có progress bar gắn vào video. Không hứa quota miễn phí; script chỉ tránh AI suy luận không cần thiết.

## Yêu cầu và giới hạn

Linux x86_64, glibc >=2.41 tương thích Debian 13, host Python >=3.8, bash/GNU tar/coreutils/unshare, kernel hỗ trợ user+network namespace và seccomp. Khuyến nghị RAM >=8 GB, >=12 GB trống trước khi nhận backup. Bộ chứa runtime mặc định dùng CPU; không giả định GPU. Nếu máy đích Ubuntu/glibc cũ hoặc cấm unshare, dừng và báo rõ; không tự nâng glibc, không sudo và không thay bằng profile mất offline. Đây là bản khôi phục đúng V4, không phải image hệ điều hành hay bản cài đa nền tảng.

Tính năng được phục hồi từ backup: Node 24.24.0, Python 3.12.16, Blender 4.3.2, FFmpeg/ffprobe 7.1.6, Remotion 4.0.551, Three.js 0.188.0, React Three Fiber/Drei, Lottie/captions/transitions, 34 template, VieNeu-TTS 3.9.2 Hải Đăng, Faster-Whisper small CPU INT8, Chromium software rendering, cache và cô lập mạng. Không có studio rigging nhân vật tổng quát hoặc tracking transition giữa các cảnh hoàn chỉnh. Cần kiểm tra lại môi trường Codex Cloud thật; không đảm bảo ABI/quyền giống máy nguồn.

## Bảo trì

`bash install.sh verify --parts /path/to/parts` kiểm tra toàn bộ 11 phần và 5 archive ghép, không cần ghi đĩa archive trung gian. `ready.json` là biên bản test, không thay thế kiểm thử sau khi đổi hệ điều hành. Không đưa model/backup/cache/output lên Git; giữ các thông báo giấy phép trong archive. 
