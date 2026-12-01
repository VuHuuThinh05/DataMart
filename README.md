# Nhóm 01 — Kho dữ liệu MiniMart

Kho dữ liệu phân tích bán hàng, khách hàng và khuyến mãi, minh họa bằng bộ dữ liệu dunnhumby Complete Journey.

## 1. Mục đích bài toán và các chức năng chính

Dự án xây dựng kho dữ liệu tập trung để tổng hợp giao dịch, phân tích hành vi mua sắm và theo dõi các chương trình ưu đãi. Dashboard phục vụ bộ phận phân tích, marketing và chăm sóc khách hàng của siêu thị. Hộ khách hàng là hộ gia đình/người mua sắm được gắn mã trong dữ liệu.

Các chức năng đã triển khai:

- **Nạp và quản lý dữ liệu:** nạp CSV qua các lớp `raw → stg → dw → src → mart`; kiểm tra dữ liệu, lưu bản ghi bị từ chối và lịch sử xử lý; phát lại dữ liệu theo lô, chống trùng và xử lý giao dịch đến muộn.
- **Kho dữ liệu:** tích hợp 7 bảng chiều, 4 bảng sự kiện và 1 bảng liên kết; quản lý lịch sử hộ khách hàng bằng SCD Type 2 và cập nhật thông tin sản phẩm bằng Type 1.
- **Mart và SQL KPI:** tổng hợp tiền mua hàng, số giỏ, số hộ, tiền mua trung bình mỗi giỏ, kết quả sử dụng coupon và thông tin quảng bá.
- **Phân nhóm RFM:** áp dụng `rfm_v1`, lấy ngày giao dịch lớn nhất làm mốc chốt và xét 365 ngày cuối. Chấm điểm bằng `PERCENT_RANK`, gồm 7 nhóm hoạt động và nhóm `Inactive`. Giữ các hộ không mua trong cửa sổ; các hộ có cùng giá trị nhận cùng điểm tương ứng.
- **Bốn trang nghiệp vụ:** Bán hàng; Hộ khách hàng; Chiến dịch và coupon; Sản phẩm và quảng bá. Có bộ lọc, biểu đồ và bảng chi tiết.
- **Theo dõi hệ thống:** trang chất lượng dữ liệu, trạng thái ETL, kiến trúc và ERD; cơ chế công bố dữ liệu và cache theo phiên bản.
- **Kiểm thử và hiệu năng:** kiểm thử tích hợp, RFM và giao diện; ba thí nghiệm gồm materialized view (BM01), phân vùng (BM02) và chỉ mục (BM03), kèm kết quả đo và kế hoạch thực thi.

Doanh số chỉ phản ánh giao dịch của các hộ có trong bộ dữ liệu, không đại diện cho toàn bộ doanh thu chuỗi siêu thị. Các phân tích quảng bá và chiến dịch mang tính mô tả, không chứng minh quan hệ nhân quả.

## 2. Môi trường, thư viện và cách chạy

### 2.1. Môi trường

| Thành phần | Phiên bản/cấu hình |
|---|---|
| Hệ điều hành dùng để chạy các script | Windows 11, PowerShell |
| Container | Docker Desktop, chế độ Linux containers |
| Điều phối container | Docker Compose v2 trở lên |
| Cơ sở dữ liệu | PostgreSQL 16, image `postgres:16` |
| Python trong container | Image `python:3.11-slim` |
| Streamlit | 1.67.0 |
| psycopg[binary] | 3.3.9 |
| pandas | 2.2.3 |
| Altair | 6.3.0 |

Các thư viện chạy ứng dụng được khai báo trong `dashboard/requirements.txt` và cài tự động khi build image. Không cần cài Python hay PostgreSQL trực tiếp trên máy nếu chạy bằng Docker. `requirements-dev.txt` chứa công cụ phát triển bổ sung, không bắt buộc cho quy trình khởi động thông thường.

Cần kết nối internet khi tải image và thư viện lần đầu; chuẩn bị đủ dung lượng cho CSV, image, cơ sở dữ liệu và các bảng thực nghiệm. Các cổng mặc định là `55433` cho PostgreSQL và `8502` cho dashboard.

### 2.2. Chuẩn bị mã nguồn và dữ liệu

Tải mã nguồn từ repository hoặc clone bằng Git:

```powershell
git clone https://github.com/VuHuuThinh05/DataMart.git
cd DataMart
```

**Repository không chứa dữ liệu CSV.** Trước khi chạy, lấy bộ dữ liệu dunnhumby Complete Journey do nhóm cung cấp riêng hoặc từ nguồn dữ liệu gốc, tạo thư mục `Data` tại thư mục gốc dự án và đặt đủ 8 file sau vào đó:

| File | Nội dung |
|---|---|
| `campaign_desc.csv` | Thông tin và thời gian chiến dịch |
| `campaign_table.csv` | Danh sách hộ nhận chiến dịch |
| `causal_data.csv` | Thông tin trưng bày/quảng bá theo sản phẩm, cửa hàng và tuần |
| `coupon.csv` | Liên kết coupon, sản phẩm và chiến dịch |
| `coupon_redempt.csv` | Các lần sử dụng coupon |
| `hh_demographic.csv` | Thông tin nhân khẩu học của hộ |
| `product.csv` | Danh mục sản phẩm |
| `transaction_data.csv` | Chi tiết giao dịch bán hàng |

Giữ nguyên tên file và cấu trúc cột nguồn. Thư mục `Data` phải nằm cùng cấp với `compose.yaml` và `start.ps1`. Chỉ clone mã nguồn sẽ chưa đủ để nạp dữ liệu.

Mặc định, pipeline chỉ nạp **2.000.000 bản ghi đầu của `causal_data.csv`**, giữ đầy đủ 7 CSV còn lại và không sửa CSV gốc. Đây là mẫu theo thứ tự nguồn, không phải mẫu đại diện. Không tìm thấy quảng bá trong mẫu không đồng nghĩa với không có quảng bá trong toàn bộ dữ liệu.

### 2.3. Khởi động và sử dụng

Mở Docker Desktop, chờ Docker hoạt động. Mở PowerShell tại thư mục chứa `compose.yaml`, rồi chạy:

```powershell
powershell -ExecutionPolicy Bypass -File .\start.ps1
```

Script khởi động PostgreSQL, build image, chạy pipeline, đối soát dữ liệu và mở dashboard:

**http://localhost:8502**

Project Docker Compose mặc định là `minimart_demo`. Khi chạy lại với cùng project và volume, dữ liệu hiện có được sử dụng lại; không tạo một cơ sở dữ liệu sạch cho mỗi lần chạy. Không chạy đồng thời nhiều bản dự án cùng dùng project này.

Để kiểm tra dữ liệu, chạy kiểm thử và tạo kết quả thí nghiệm:

```powershell
powershell -ExecutionPolicy Bypass -File .\verify.ps1
powershell -ExecutionPolicy Bypass -File .\run_tests.ps1
powershell -ExecutionPolicy Bypass -File .\run_benchmarks.ps1
```

- `verify.ps1`: đối soát dữ liệu đang công bố, lưu kết quả vào `evidence/verification.json`.
- `run_tests.ps1`: chạy kiểm thử trên cơ sở dữ liệu thử nghiệm riêng. Dữ liệu kiểm thử nhỏ được tạo tự động.
- `run_benchmarks.ps1`: chạy BM01 trên snapshot dữ liệu công bố và BM02/BM03 trên 520.000 dòng dữ liệu tổng hợp. Kết quả lưu trong `evidence/bm01/` và `evidence/bm02_bm03/`. Thời gian đo là thời gian truy vấn cơ sở dữ liệu, không phải thời gian tải toàn bộ dashboard.

Để demo nạp và phát lại trên cơ sở dữ liệu mới:

```powershell
powershell -ExecutionPolicy Bypass -File .\demo_clean.ps1
```

Script tạo project riêng có timestamp, dùng cổng PostgreSQL `55434` và dashboard `8503`. Cần bảo đảm hai cổng này đang trống. Quy trình gồm nạp, đối soát, đo hiệu năng và phát lại dữ liệu; không xóa volume của project đang dùng.

Sao lưu và dừng hệ thống thông thường:

```powershell
powershell -ExecutionPolicy Bypass -File .\backup.ps1
docker compose -p minimart_demo stop
```

Bản sao lưu được tạo trong `backups/`. Lệnh `stop` giữ lại dữ liệu. Không dùng `docker compose down -v` nếu cần giữ cơ sở dữ liệu hiện có.

## 3. Cấu trúc thư mục và các file quan trọng

| Đường dẫn | Vai trò |
|---|---|
| `README.md` | Giới thiệu và hướng dẫn chạy dự án |
| `compose.yaml` | Cấu hình PostgreSQL, dashboard, công cụ ETL, lịch chạy và môi trường kiểm thử |
| `Data/` | Đặt 8 CSV nguồn trước khi chạy; dữ liệu không được đưa lên Git |
| `dashboard/app.py` | Giao diện Streamlit, truy vấn hiển thị và bộ lọc |
| `dashboard/Dockerfile` | Đóng gói môi trường Python và dashboard |
| `dashboard/requirements.txt` | Các thư viện và phiên bản của ứng dụng |
| `scripts/etl.py` | Nạp dữ liệu, kiểm tra, audit và công bố mart |
| `scripts/model.py` | Khai báo cấu trúc dữ liệu nguồn |
| `scripts/scd.py`, `scripts/product_update.py` | Xử lý lịch sử hộ và cập nhật sản phẩm |
| `scripts/verify.py` | Đối soát kho dữ liệu, mart và RFM |
| `scripts/benchmark.py` | Thí nghiệm materialized view — BM01 |
| `scripts/benchmark_design.py` | Thí nghiệm phân vùng và chỉ mục — BM02/BM03 |
| `scripts/check_benchmarks.py` | Kiểm tra kết quả thí nghiệm và phiên bản công bố |
| `scripts/profiling/` | Khảo sát kiểu dữ liệu, khóa, trùng lặp và quan hệ giữa các CSV |
| `sql/00_schema.sql` đến `sql/04_source_views.sql` | Khởi tạo schema, cấu trúc DW, bảng vận hành, nạp DW và tạo lớp nguồn cho mart |
| `sql/10_marts.sql` | Định nghĩa các mart phân tích |
| `sql/11_rfm_v1.sql` | Hàm RFM và materialized view RFM theo `rfm_v1` |
| `sql/20_kpi_examples.sql`, `sql/21_review_kpis.sql` | Truy vấn KPI, đối soát và giải thích số liệu |
| `sql/design/` | SQL thiết kế và thực nghiệm độc lập; không chạy bổ sung vào pipeline chính |
| `tests/` | Kiểm thử kiến trúc, tích hợp, RFM, nâng cấp, giới hạn dữ liệu và giao diện |
| `evidence/` | Kết quả đối soát, kiểm thử, khảo sát và thí nghiệm; đọc metadata để xác định môi trường và lần chạy |
| `docs/architecture/` | ERD, bus matrix và mô tả grain của các bảng sự kiện |
| `docs/data_dictionary/` | Từ điển dữ liệu dạng CSV/XLSX |
| `docs/MAPPING_VA_QUY_TAC.md` | Ánh xạ dữ liệu và các quy tắc xử lý |
| `docs/RFM_V1.md` | Đặc tả RFM thống nhất của nhóm |
| `docs/DEMO_10_PHUT.md` | Kịch bản demo các chức năng |
| `docs/DEMO_HIEU_NANG.md` | Hướng dẫn demo và đọc kết quả hiệu năng |
| `start.ps1` | Khởi động hệ thống và chạy pipeline |
| `verify.ps1`, `run_tests.ps1` | Chạy đối soát và kiểm thử |
| `run_benchmarks.ps1`, `run_bm01.ps1` | Chạy toàn bộ thí nghiệm hoặc riêng BM01 |
| `demo_clean.ps1` | Demo trên project và cơ sở dữ liệu mới |
| `cap_nhat_giao_dien.ps1` | Build lại dashboard và chạy ba thí nghiệm trên dữ liệu hiện có |
| `backup.ps1` | Sao lưu PostgreSQL |
| `requirements-dev.txt` | Công cụ phát triển bổ sung |

Các thư mục như `fixtures/` và `backups/` được tạo khi chạy kiểm thử hoặc sao lưu, không cần có sẵn khi clone mã nguồn.

## 4. Thành viên nhóm và phân công

| Thành viên | Phân công |
|---|---|
| Phạm Minh Khánh | Thiết kế kho dữ liệu, DDL và ràng buộc, ERD, SCD Type 2; thiết kế thí nghiệm phân vùng và chỉ mục (BM02/BM03) |
| Nguyễn Thanh Lam | Đề xuất nghiệp vụ, khảo sát dữ liệu, xác định grain và nguồn gốc dữ liệu, tiêu chí kiểm thử; đặc tả RFM |
| Nguyễn Hải Long | ETL, tích hợp pipeline, kiểm tra dữ liệu và vận hành theo lô |
| Vũ Hữu Thịnh — B23DCKD066 | Data Mart, SQL KPI, phân tích và dashboard, trang chất lượng dữ liệu, cache/công bố; thí nghiệm materialized view (BM01) |

Mã nguồn được tổ chức theo chức năng dùng chung cho nhóm, không tách thư mục theo tên thành viên.
