# Đặc tả RFM thống nhất với  rfm_v1
Mart phục vụ người phân tích của siêu thị, marketing và chăm sóc khách hàng; hộ là hộ gia đình/người mua, không phải hộ kinh doanh.

- `as_of_day = MAX(source_day)` của FactSales đã công bố, hiện kỳ vọng 711. `window_days=365`; cửa sổ gồm hai đầu `[as_of_day-364, as_of_day]`.
- R = ngày chốt − ngày mua cuối trong cửa sổ; F = COUNT DISTINCT BasketKey; M = SUM SALES_VALUE trong FactSales. Kho giữ tiền NUMERIC(18,2); ETL làm tròn từng dòng nguồn trước khi nạp fact, raw/stg giữ nguyên.
- Giữ giao dịch SALES_VALUE=0 và nhiên liệu. Không thêm bộ lọc ngành hàng vào tập chấm điểm.
- Chỉ hộ có F>0 tham gia phân vị. Công thức `LEAST(5,1+FLOOR(5*PERCENT_RANK()))`; R ORDER BY giảm dần, F/M tăng dần, không mã hộ làm khóa phụ. Đồng giá trị ⇒ đồng điểm. Các nhóm điểm không nhất thiết có số hộ bằng nhau. Nếu chỉ một hộ hoạt động hoặc toàn bộ giá trị bằng nhau, PERCENT_RANK=0, điểm tương ứng bằng 1 theo đúng công thức.

| Ưu tiên | Phân khúc | Điều kiện trên điểm |
|---|---|---|
| 1 | Champions | R≥4 và F≥4 và M≥4 |
| 2 | Loyal | R≥3 và F≥4 |
| 3 | New | R≥4 và F=1 |
| 4 | Potential | R≥3 và F≥2 |
| 5 | At Risk | R≤2 và F≥3 |
| 6 | Lost | R=1 và F≤2 |
| 7 | Hibernating | Còn lại |

Hộ F=0 được xét trước bảng trên: `segment=Inactive`, hiển thị Không hoạt động trong cửa sổ; F=M=0; R và ba điểm NULL. `last_purchase_day` là ngày mua gần nhất đến mốc chốt (ngoài cửa sổ nếu Inactive), NULL nếu không có. Không tham gia phân vị.

Một dòng cho mỗi DISTINCT `dw.dim_household.household_id`, không mỗi phiên bản surrogate household_key. Để tương thích dashboard, `mart.household_rfm.household_key` là bí danh BIGINT của mã hộ nghiệp vụ, bằng cột `household_id` của mart; không phải surrogate của DW. `mart.demographic_history` materialize toàn bộ lịch sử DimHousehold, từ đó lấy tập mã hộ và thuộc tính có hiệu lực tại ngày chốt. Snapshot và hàm `mart.rfm_at` dùng cùng một định nghĩa.

Tên vật lý: **mart.household_rfm**. Tên `mart_household_rfm` trong thuyết minh chỉ là cách gọi logic. Mart lưu as_of_day, window_days, rule_version, last_purchase_day và các chỉ số/điểm.

BasketKey trong mã nguồn là chuỗi `household_id:basket_id:day:store_id`; không bằng chuỗi BASKET_ID gốc. Chỉ khi kiểm tra không có BASKET_ID ánh xạ sang nhiều BasketKey, hai cách COUNT DISTINCT mới tương đương trên dataset đó. Xem K03 trong `sql/21_review_kpis.sql`.

New/Lost/At Risk là nhãn quy tắc mô tả, không phải kết luận đã chứng minh về khách mới/rời bỏ hay mô hình dự báo. Bộ lọc phân khúc/thu nhập trên UI áp dụng SAU chấm điểm, không thay tập phân vị.

## Kiểm thử

`tests/test_rfm_v1.py`: cửa sổ gồm ngày 347 và 711, loại 346; Inactive/never-bought; zero sales; SCD2; từng chiều tie; thứ tự điểm; cùng kết quả khi chạy lại; snapshot bằng hàm; exhaustive 125 tổ hợp điểm. `scripts/verify.py`: đối soát RFM trên dữ liệu công bố, không cố định 2500 khi dùng fixture.
