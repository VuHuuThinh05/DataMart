# SQL thiết kế và thực nghiệm độc lập

Các thư mục schema/, scd/ và benchmarks/ lưu bài thiết kế ban đầu theo chức năng. Đây không phải các bước bổ sung cần chạy sau start.ps1.

- DDL được ứng dụng sử dụng nằm ở sql/00_schema.sql, 01_dw.sql và các file đánh số cùng cấp; scripts/etl.py quyết định thứ tự chạy.
- SQL trong thư mục này giữ nguyên để đối chiếu thiết kế; một số dùng database minimart_dw, cấu trúc riêng và có lệnh DROP/TRUNCATE. Chỉ dùng trên database thử nghiệm riêng phù hợp với thiết kế đó.
- Kiểm thử SCD2 của bản tích hợp nằm trong tests/; chạy run_tests.ps1.
- Ba phép đo hiệu năng chính thức của bản tích hợp chạy bằng run_benchmarks.ps1; không lấy ảnh/kết quả cũ làm kết quả đo trên máy hiện tại.
