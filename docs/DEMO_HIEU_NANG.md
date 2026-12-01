# Demo hiệu năng có thể tái lập

## Chuẩn bị

Docker Desktop Linux containers, đủ dung lượng cho raw/stg/DW/MV; 8 CSV trong Data. Causal mặc định chỉ 2 triệu bản ghi. Đóng các tác vụ nặng không liên quan. Ghi CPU/RAM, Docker resource limits và ổ lưu Docker vào biên bản; scripts ghi engine/settings/host nhìn thấy trong container.

## Một lệnh demo sạch

Tại thư mục gốc:

```powershell
powershell -ExecutionPolicy Bypass -File .\demo_clean.ps1
```

Tự tạo tên project `minimart_clean_YYYYMMDD_HHMMSS`; từ chối project đã có volume. PostgreSQL 55434, web 8503, bằng chứng riêng `evidence/<project>/`. Không xóa môi trường demo cũ. Nếu cổng đang bận, dừng project sạch lần trước trước khi chạy lần mới. Project mới có volume mới nhưng image/cache build có thể dùng lại.

Script nạp dữ liệu → verify → BM01 → BM02/BM03 → replay ETL → verify lần hai → mở web. Replay phải SKIPPED và không tăng fact. Khi lỗi, dừng tại lệnh thất bại; không ghi PASS. Giữ volume/log để kiểm tra. Ghi lại tên project in đầu terminal.

Kết thúc buổi demo:

```powershell
docker compose -p TEN_PROJECT_DA_IN_RA stop
```

## Đo trên bản công bố đang chạy

```powershell
powershell -ExecutionPolicy Bypass -File .\verify.ps1
powershell -ExecutionPolicy Bypass -File .\run_benchmarks.ps1
```

BM01: snapshot thật từ mart.sales_base, 3 warmup mỗi biến thể, 15 cặp luân phiên, cổng kiểm tra kết quả bằng nhau; lưu plans, timings.csv, summary.json, queries.sql. Lưu create_ms, refresh_ms, mv_bytes. Không dùng số từ evidence/tests/artifacts để báo cáo trên dữ liệu thật.

BM02/BM03: 520.000 dòng generate_series cố định; kiểm tra multiset bằng nhau; 3 warmup và 15 lượt xoay thứ tự; lưu từng plan. Phân vùng và index được thử riêng, không đánh tráo thành một biến thể “tối ưu tất cả”.

Môi trường sạch không phải cache lạnh. Tất cả phép đo là cache ấm, không purge OS/DB cache. Execution Time không gồm dựng giao diện, truyền HTTP và render trình duyệt. Streamlit cache không tham gia phép đo SQL trực tiếp.


