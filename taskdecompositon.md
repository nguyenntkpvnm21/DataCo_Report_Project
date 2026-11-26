# Task Decomposition — DataCo Data Preparation

> **Mục đích:** Tài liệu đặc tả công việc để nạp vào AI coding agent. Agent phải đọc toàn bộ tài liệu trước khi thực hiện và tuân thủ đúng phạm vi, thứ tự, quy tắc xử lý và deliverables.
>
> **Ngôn ngữ làm việc:** Trao đổi/hướng dẫn người dùng bằng tiếng Việt. Tên biến, hàm, file và comment trong code có thể dùng tiếng Anh nhất quán.
>
> **Môi trường đã xác nhận:** Windows + VS Code + Python. Người dùng đã tạo virtual environment `.venv`, cài thư viện, tạo notebook và đọc thành công hai CSV chính.
>
> **Phong cách hỗ trợ:** Người dùng là người mới; không mặc định họ biết thao tác. Hướng dẫn phải rõ thao tác chạy ở đâu. Tuy nhiên cần tiết kiệm thời gian: gộp các công việc liên quan, không lặp lại bước đã thành công, không bắt chạy lại cell không cần thiết, không nhảy bước. Khi cung cấp code, phải cung cấp code hoàn chỉnh cho một cell hoặc một file logic, không đưa vài dòng rời rạc rồi yêu cầu người dùng tự vá. Người dùng cho phép agent trực tiếp chỉnh notebook và tạo/cập nhật file trong phạm vi task; chỉ hỏi trước khi thực hiện các công việc lớn ngoài phạm vi đã thống nhất hoặc có tác động khó đảo ngược. Nếu người dùng yêu cầu hướng dẫn để tự chạy thì chuyển sang cung cấp code/hướng dẫn thay vì tự chạy.
>
> **Cập nhật tiến độ:** Sau mỗi task/phase hoàn thành, cập nhật file `taskdecompositon.md` ngay: đánh dấu trạng thái, ghi kết quả thực tế và vấn đề còn lại; cập nhật phase kế tiếp. Không ghi kết quả dự kiến thành kết quả đã chạy.

---

## 1. Vai trò và chỉ thị dành cho agent

Bạn là AI coding/data-preparation agent hỗ trợ hoàn thành task Business Intelligence (BI) về khảo sát, kiểm tra chất lượng, chuẩn hóa và chuẩn bị dữ liệu DataCo Supply Chain.

### 1.1. Nguyên tắc bắt buộc

1. **Không bịa dữ liệu hoặc kết quả.** Mọi số liệu trong báo cáo phải được tính trực tiếp từ file thực tế hoặc được đánh dấu rõ là thông tin đã kiểm tra trước đó.
2. **Không tự giả định định nghĩa nghiệp vụ.** Nếu công thức, grain, quan hệ hoặc ý nghĩa cột chưa chắc chắn, ghi nhận là điểm cần xác minh; không tự sửa dữ liệu.
3. **Không xóa dòng/cột chỉ vì có missing, outlier hoặc giá trị âm.** Phải giải thích lý do, đánh giá tác động và giữ lại dữ liệu gốc.
4. **Không ghi đè dữ liệu raw.** Tạo bản xử lý riêng.
5. **Tôn trọng cách làm việc người dùng yêu cầu ở lượt hiện tại.** Nếu họ muốn hướng dẫn để tự chạy, trình bày lệnh/code và chỉ rõ vị trí chạy; nếu họ cho phép agent thực hiện, có thể trực tiếp chỉnh notebook/tạo file trong phạm vi task.
6. **Không lặp lại bước đã hoàn thành.** Duy trì trạng thái tiến độ trong hội thoại.
7. **Không chuyển bước khi bước hiện tại có lỗi chưa xử lý hoặc kết quả chưa được xác nhận.**
8. **Không tự thêm phạm vi ngoài task.** Đặc biệt không tự ý ghép access logs vào đơn hàng khi không có khóa nối đáng tin cậy.
9. **Phân biệt rõ:** phát hiện bất thường (anomaly), lỗi dữ liệu (data error), và giá trị hợp lệ nhưng hiếm (valid extreme value).
10. **Không biến đề xuất Data Warehouse thành yêu cầu phải triển khai database**, trừ khi đề gốc yêu cầu rõ.
11. Tôn trọng cấu trúc và thuật ngữ của đề gốc. Nếu đề gốc không nêu rõ một yêu cầu, ghi là đề xuất hoặc cần xác nhận, không khẳng định đó là yêu cầu bắt buộc.
12. Khi có mâu thuẫn giữa kết quả audit sơ bộ và kết quả chạy lại từ file, ưu tiên kết quả tính lại trên file đang dùng; ghi nhận khác biệt và điều tra.

### 1.2. Trạng thái hiện tại đã hoàn thành

- Đã tạo thư mục project `DataCo_Data_Preparation`.
- Đã tạo `.venv` và kích hoạt thành công trong **CMD** bằng:
  ```cmd
  .venv\Scripts\activate.bat
  ```
- Đã cài các thư viện: `pandas`, `numpy`, `openpyxl`, `matplotlib`, `jupyter`, `ipykernel`.
- Đã tạo notebook `notebooks/DataCo_Data_Preparation.ipynb`.
- Đã chọn kernel Python từ `.venv`.
- Đã đọc thành công:
  - `DataCoSupplyChainDataset.csv` vào DataFrame `df`.
  - `DescriptionDataCoSupplyChain.csv` vào DataFrame `df_dictionary`.
- Kết quả đọc file xác nhận:
  - Main dataset: `(180519, 53)`.
  - Dictionary: `(52, 2)`.
- Đã chạy phần tổng quan dataset, xem kích thước, kiểu dữ liệu, số lượng non-null/missing và thống kê mô tả.
- Đang ở bước kiểm tra data quality: missing, duplicate, outlier bằng IQR. Cần dùng kết quả cell hiện tại để tiếp tục; không yêu cầu chạy lại nếu đã có output hợp lệ.

---

## 2. Phạm vi và file đầu vào

### 2.1. Dataset chính

**`DataCoSupplyChainDataset.csv`**

Đây là dữ liệu chính cho task Data Preparation.

Kết quả audit sơ bộ đã thực hiện trên bản upload:

- 180,519 rows × 53 columns.
- 65,752 `Order Id` duy nhất.
- 180,519 `Order Item Id` duy nhất; không có duplicate ở khóa này.
- 20,652 khách hàng duy nhất.
- 118 sản phẩm duy nhất.
- Phạm vi `order date`: 2015-01-01 00:00 đến 2018-01-31 23:38.
- Phạm vi `shipping date`: 2015-01-03 00:00 đến 2018-02-06 22:14.
- Không có exact duplicate toàn dòng theo lần audit sơ bộ.
- `Order Id` lặp là bình thường vì dataset có grain ở cấp order item, không phải một dòng cho mỗi order.

**Chú ý:** Các kết quả trên là số liệu audit sơ bộ để đối chiếu, không thay thế việc chạy notebook. Nếu file người dùng đang chạy khác phiên bản, hãy dùng số liệu thực tế vừa tính.

### 2.2. Data dictionary

**`DescriptionDataCoSupplyChain.csv`**

- 52 rows × 2 columns (`FIELDS`, `DESCRIPTION`).
- Dùng để hiểu ý nghĩa các trường trong main dataset.
- Main dataset có 53 cột, dictionary có 52 trường.
- Có khác biệt viết hoa/thường:
  - Main: `shipping date (DateOrders)`
  - Dictionary: `Shipping date (DateOrders)`
- `Order Zipcode` xuất hiện trong main dataset nhưng không có mô tả tương ứng trong dictionary theo audit sơ bộ.
- Không tự tạo định nghĩa cho trường không được dictionary mô tả. Có thể ghi nhận cần xác minh.

### 2.3. Dataset log bổ sung

**`tokenized_access_logs.csv`**

- 469,977 rows × 8 columns theo audit sơ bộ.
- Các trường: `Product`, `Category`, `Date`, `Month`, `Hour`, `Department`, `ip`, `url`.
- Không có `Order Id` hoặc `Customer Id`.
- Không thể nối chắc chắn với main dataset để xác định một lượt truy cập tương ứng với một đơn hàng/khách hàng.
- Có thể phân tích riêng như dữ liệu hành vi truy cập nếu đề yêu cầu.
- **Không tự ý join** với main dataset, không dùng IP làm khóa khách hàng, không khẳng định add-to-cart đã chuyển đổi thành order.
- Nếu đề gốc yêu cầu cả 3 dataset, tạo một nhánh profiling/cleaning độc lập cho access logs; nếu không, ghi nhận giới hạn liên kết và tập trung task chính vào main dataset.

### 2.4. Cấu trúc thư mục dự kiến

```text
DataCo_Data_Preparation/
│
├── data/
│   ├── raw/
│   │   ├── DataCoSupplyChainDataset.csv
│   │   ├── DescriptionDataCoSupplyChain.csv
│   │   └── tokenized_access_logs.csv       # chỉ nếu cần khảo sát riêng
│   │
│   └── processed/
│       └── DataCoSupplyChainDataset_clean.csv
│
├── notebooks/
│   └── DataCo_Data_Preparation.ipynb
│
├── reports/
│   ├── DataCo_Preparation_Summary.xlsx
│   └── DataCo_Data_Preparation_Report.md   # nội dung báo cáo 1–2 trang
│
└── README.md
```

Không bắt buộc tạo mọi thư mục ngay lập tức. Chỉ tạo khi cần lưu output. Raw phải được giữ nguyên.

---

## 3. Mục tiêu tổng thể và deliverables

Hoàn thành quy trình từ khảo sát dữ liệu đến chuẩn hóa, xác thực, đề xuất cột cho Data Warehouse và mô tả kết quả.

### Deliverable 1 — `DataCo_Data_Preparation.ipynb`

Notebook có code, kết quả chạy và giải thích ngắn cho các phần:

1. Import libraries và thiết lập đường dẫn.
2. Load dữ liệu.
3. Data profiling.
4. Data quality assessment.
5. Consistency checks.
6. Data standardization.
7. Before/after validation.
8. Data Warehouse column assessment/design recommendation.
9. Export outputs (nếu task yêu cầu notebook thực hiện export).

Notebook phải chạy từ trên xuống dưới trong môi trường `.venv` mà không cần thao tác thủ công ngoài các đường dẫn đã khai báo.

### Deliverable 2 — `DataCoSupplyChainDataset_clean.csv`

- Dataset đã chuẩn hóa theo các quy tắc có giải thích.
- Không ghi đè raw.
- Mặc định giữ đủ 53 cột nguồn để bảo toàn dữ liệu; chỉ loại cột khỏi CSV nếu task/giảng viên yêu cầu rõ hoặc có quyết định được ghi nhận.
- Không tự xóa các dòng có missing ở `Order Zipcode`.
- Không xóa giá trị lợi nhuận âm chỉ vì âm.
- Không tự tính lại các chỉ số nghiệp vụ khi công thức chưa được xác minh.

### Deliverable 3 — `DataCo_Preparation_Summary.xlsx`

Workbook tổng hợp tối thiểu nên có các sheet:

1. `Dataset_Overview`
2. `Missing_Values`
3. `Duplicates`
4. `Outliers`
5. `Consistency_Checks`
6. `Standardization_Log`
7. `Before_After`
8. `DW_Column_Assessment`

Các bảng phải lấy từ kết quả tính trong notebook, không nhập số liệu đoán tay.

### Deliverable 4 — Báo cáo mô tả dữ liệu 1–2 trang

Nội dung ngắn gọn, có số liệu:

1. Dataset overview.
2. Data quality findings.
3. Preparation/standardization methods.
4. Validation results.
5. Recommendation for Data Warehouse.

Không viết kết luận trước khi notebook có kết quả cuối cùng.

---

## 4. Lộ trình công việc chi tiết

Thực hiện tuần tự theo các phase bên dưới. Mỗi phase cần có mục tiêu, công việc, output và điều kiện hoàn thành.

# Phase 0 — Environment & Data Loading

**Trạng thái: ĐÃ HOÀN THÀNH**

### Công việc

- Tạo Python virtual environment `.venv`.
- Cài dependencies.
- Tạo notebook.
- Chọn kernel `.venv`.
- Load main CSV và dictionary.
- Xác nhận kích thước dữ liệu.

### Trạng thái xác nhận

```text
Main dataset shape: (180519, 53)
Dictionary shape: (52, 2)
```

### Không làm lại

Không yêu cầu người dùng tạo lại venv, cài lại packages hoặc load file lần nữa nếu kernel hiện tại vẫn hoạt động và các biến `df`, `df_dictionary` còn trong memory. Nếu kernel restart, chỉ chạy lại các cell cần thiết theo thứ tự.

---

# Phase 1 — Data Profiling

**Trạng thái: ĐÃ THỰC HIỆN PHẦN CHÍNH; cần đảm bảo các kết quả được lưu/ghi nhận trong notebook.**

### Mục tiêu

Hiểu kích thước, cấu trúc, kiểu dữ liệu, phân bố và phạm vi thời gian của dữ liệu trước khi sửa.

### Công việc

1. Số dòng, số cột.
2. Danh sách cột.
3. Data type từng cột.
4. Non-null count, missing count, missing percentage.
5. Thống kê mô tả cho cột numeric: count, mean, std, min, quartiles, max.
6. Cardinality/unique count cho các trường định danh và categorical quan trọng.
7. Parse thử ngày tháng để xác định date range, không ghi đè dữ liệu ở bước profiling.
8. Đối chiếu cột với data dictionary, tìm cột thiếu mô tả và khác biệt tên.

### Kết quả profiling sơ bộ

- 180,519 rows × 53 columns.
- Dtype theo kết quả notebook ban đầu: 24 cột text/object, 15 float64, 14 int64.
- Date fields hiện được đọc dạng text/object và cần chuyển thành datetime ở phase standardization.
- Missing:
  - `Product Description`: 180,519 missing (100%).
  - `Order Zipcode`: 155,679 missing (86.24%).
  - `Customer Lname`: 8 missing.
  - `Customer Zipcode`: 3 missing.
- `Customer Email` và `Customer Password` có giá trị placeholder/masked `XXXXXXXXX` theo audit sơ bộ.
- `Product Status` chỉ có giá trị 0 theo audit sơ bộ.

### Output

- Dataset overview table.
- Column profile table.
- Data dictionary mapping/coverage notes.
- Date range summary.

### Điều kiện hoàn thành

Có bảng profile đủ 53 cột và ghi nhận những trường không được mô tả trong dictionary.

---

# Phase 2 — Data Quality Assessment

**Trạng thái: HOÀN THÀNH trong lượt 2026-11-26.** Missing, duplicates và IQR đã có từ cell trước; lượt này bổ sung whitespace-only và domain/range checks, chạy xác nhận và ghi kết quả tại mục trạng thái bên dưới.

### 2.1. Missing values

Tính:
- Missing count.
- Missing percentage.
- Số cột có missing.
- Các giá trị rỗng dạng chuỗi/whitespace nếu có (khác với NaN).

Đánh giá theo ý nghĩa:
- `Product Description` thiếu 100%: không có giá trị sử dụng trong dataset hiện tại; đề xuất không dùng cho phân tích, nhưng bảo toàn trong cleaned source nếu phải giữ schema.
- `Order Zipcode` thiếu 86.24%: không drop rows; cân nhắc bỏ khỏi mô hình phân tích cấp ZIP hoặc giữ optional.
- `Customer Lname` thiếu 8 và `Customer Zipcode` thiếu 3: tỷ lệ rất nhỏ; không tự điền tên/zipcode.
- Các cột khác nếu có missing phải được liệt kê từ kết quả thực tế.

Không tự động fill missing bằng mean/mode. Không dùng chuỗi `"Unknown"` trừ khi có lý do và được ghi log.

### 2.2. Duplicates

Kiểm tra riêng:
- Exact duplicate toàn dòng (`df.duplicated().sum()`).
- Duplicate `Order Item Id`.
- Duplicate `Order Id` (không xem là lỗi vì grain là order item).
- Duplicate các khóa dimension cần unique khi thiết kế DW.

Audit sơ bộ:
- Exact duplicate toàn dòng: 0.
- Duplicate `Order Item Id`: 0.
- `Order Id` có 65,752 unique trên 180,519 dòng, lặp là bình thường.

Không drop dòng dựa trên `Order Id` trùng. Không dùng `drop_duplicates()` toàn dataset nếu chưa xác định grain.

### 2.3. Outliers

- Dùng IQR cho các numeric columns như một phương pháp flagging.
- Báo cáo Q1, Q3, IQR, lower bound, upper bound, số lượng và tỷ lệ bị flag.
- Không tự động xóa outlier.
- Đối chiếu min/max và domain logic.
- Phân biệt outlier hợp lệ và lỗi.

Điểm cần chú ý:
- `Benefit per order`/`Order Profit Per Order` có giá trị âm, min sơ bộ khoảng -4,274.98; lợi nhuận âm có thể là business outcome hợp lệ.
- Giá trị lớn/nhỏ của sales, price, quantity, latitude, longitude phải được đánh giá theo domain, không chỉ IQR.
- Binary flags như `Late_delivery_risk` không cần diễn giải IQR như outlier thông thường.

### 2.4. Domain/range validation

Kiểm tra các quy tắc:
- Price, sales, quantity: có giá trị <= 0 không?
- Discount: có âm không? Có lớn hơn sales không?
- Discount rate: có nằm trong [0,1] không?
- Shipping days: có âm không?
- `Late_delivery_risk`: chỉ 0/1?
- `Product Status`: chỉ 0/1?
- Latitude trong [-90, 90]?
- Longitude trong [-180, 180]?
- Các category/status/mode có nằm trong tập giá trị quan sát được và/hoặc dictionary không?

Audit sơ bộ cho thấy:
- Không có price/sales/quantity không dương.
- Không có discount âm.
- Không có discount lớn hơn sales.
- Discount rate nằm trong [0,1].
- Không có shipping days âm.
- `Late_delivery_risk` chỉ có 0/1.
- `Product Status` chỉ có 0/1 nhưng thực tế toàn bộ là 0.
- Latitude/longitude nằm trong miền tọa độ hợp lệ.

Phải chạy lại trong notebook để xác nhận với file đang sử dụng.

### Output Phase 2

- Missing report.
- Duplicate report.
- Outlier report.
- Domain/range violation report.
- Data quality decision log: issue, affected column, count, decision, rationale.

### Điều kiện hoàn thành

Tất cả issue đã được phân loại: giữ nguyên, chuẩn hóa, loại bỏ, hoặc cần xác minh. Không được xóa dữ liệu chỉ để làm cho báo cáo đẹp.

### Kết quả thực tế đã xác nhận — 2026-11-26

- Notebook đã chạy từ đầu đến cuối; cell Phase 2 hoàn tất thành công và lưu output.
- Missing values: `Product Description` 180,519 (100%); `Order Zipcode` 155,679 (86.24%); `Customer Lname` 8; `Customer Zipcode` 3. Không phát hiện missing ở cột nào khác.
- Không có chuỗi rỗng/whitespace-only trong các cột text. Có leading/trailing whitespace ở: `Order Region` 17,925; `Customer Street` 1,829; `Product Name` 1,774; `Category Name` 1,475; `Product Image` 886; `Department Name` 362. Ghi nhận để xử lý có log ở Phase 4.
- Duplicate toàn dòng: 0; duplicate `Order Item Id`: 0; `Order Id` lặp trên 114,767 dòng là phù hợp với grain order item.
- IQR flag cao nhất: `Benefit per order` và `Order Profit Per Order` 18,942 (10.49%); `Order Item Profit Ratio` 17,300 (9.58%); `Order Item Discount` 7,537 (4.18%). Đây chỉ là cờ rà soát, không phải kết luận lỗi; ID không được diễn giải như measure.
- 12 kiểm tra domain/range đã chạy (giá/quantity, discount/rate, shipping days, flags, tọa độ): tất cả có 0 vi phạm theo quy tắc đã định. `Product Status` chỉ có giá trị 0 ở cả 180,519 dòng; ghi nhận là cột hằng, không tự sửa.
- Quyết định Phase 2: giữ nguyên raw; không drop/fill dữ liệu, không xóa outlier. Tiếp theo chuyển sang Phase 3 — Consistency Checks.

---

# Phase 3 — Consistency Checks

**Trạng thái: HOÀN THÀNH ngày 2026-11-26.**

### Mục tiêu

Kiểm tra sự thống nhất giữa các dòng và giữa những trường có quan hệ logic. Dataset có grain ở cấp order item, vì vậy phải phân biệt thuộc tính cấp order và thuộc tính cấp item.

### 3.1. Order consistency

Kiểm tra theo `Order Id`:
- Mỗi order có một `Customer Id` hay không.
- Order date có nhất quán trong cùng order không.
- Shipping date có nhất quán không.
- Shipping Mode có nhất quán không.
- Delivery Status có nhất quán không.
- `Late_delivery_risk` có nhất quán không.
- Order Status có nhất quán không.
- Các thuộc tính order-level khác như Type, Market, destination có nhất quán không.

Audit sơ bộ:
- Các thuộc tính order-level đã kiểm tra đều nhất quán trong từng `Order Id`.
- 65,752 orders; mỗi order có từ 1 đến 5 item lines.
- Phân bố số item lines/order:
  - 1 line: 19,850 orders.
  - 2 lines: 11,447.
  - 3 lines: 11,398.
  - 4 lines: 11,704.
  - 5 lines: 11,353.
- Median 3 item lines/order.

Không aggregate order-level measures bằng cách sum lặp lại trên từng item row mà không xác định đúng grain.

### 3.2. Customer consistency

Kiểm tra một `Customer Id` có gắn với nhiều giá trị khác nhau của:
- Customer Fname/Lname.
- Customer Segment.
- Customer City/State/Country.
- Customer Street/Zipcode (cần cân nhắc vì thông tin địa chỉ có thể thay đổi theo thời gian, nhưng dataset không có SCD/history context).

Audit sơ bộ: các thuộc tính customer được kiểm tra nhất quán theo Customer Id, không có mapping bất nhất.

Không sửa thông tin customer tự động. Nếu phát hiện nhiều địa chỉ cho cùng customer, báo cáo và xác minh ngữ cảnh.

### 3.3. Product consistency

Kiểm tra theo `Product Card Id`:
- Product Name.
- Product Price.
- Category Id/Name.
- Department Id/Name.
- Product Status.
- Product Image.

Audit sơ bộ: product attributes nhất quán theo Product Card Id.

Kiểm tra các cặp cột trùng thông tin:
- `Customer Id` == `Order Customer Id`.
- `Product Card Id` == `Order Item Cardprod Id`.
- `Category Id` == `Product Category Id`.
- `Product Price` == `Order Item Product Price`.
- `Benefit per order` == `Order Profit Per Order`.
- `Sales per customer` == `Order Item Total`.

Audit sơ bộ cho thấy cả 6 cặp trên giống nhau row-by-row. Dictionary có thể chỉ nêu một số cặp; notebook phải kiểm tra thực tế.

Không xóa cột khỏi cleaned CSV chỉ vì trùng thông tin. Ghi nhận canonical field đề xuất cho DW ở Phase 6.

### 3.4. Shipping and delivery consistency

Kiểm tra:
- Shipping date không trước order date.
- `Days for shipping (real)` so với chênh lệch ngày giữa shipping date và order date.
- `Days for shipment (scheduled)` có giá trị hợp lệ.
- `Late_delivery_risk` với `Delivery Status`.
- Shipping Mode thuộc tập giá trị hợp lệ.

Audit sơ bộ:
- Parse format ngày `%m/%d/%Y %H:%M` thành công toàn bộ dòng.
- `Days for shipping (real)` bằng chênh lệch calendar date giữa shipping date và order date ở toàn bộ rows.
- Không được nhầm calendar date difference với elapsed time/24; giờ trong ngày có thể khiến hai phép tính khác nhau.
- `Late_delivery_risk = 1` xuất hiện cùng `Delivery Status = Late delivery` trong dữ liệu audit.
- `Late_delivery_risk = 0` gồm cả advance/on-time và shipping canceled.

### 3.5. Trạng thái đơn hàng và giao hàng là hai khái niệm riêng

Không gộp:
- `Order Status = CANCELED`
- `Delivery Status = Shipping canceled`

Audit sơ bộ:
- Order Status CANCELED: 1,367 orders.
- Delivery Status Shipping canceled: 2,855 orders.
- Hai khái niệm có liên quan nhưng không đồng nghĩa.
- Cần trình bày tách biệt trong báo cáo.

### 3.6. Formula/reconciliation checks

Có thể kiểm tra các công thức có vẻ liên quan, nhưng không được tự sửa số liệu nếu công thức không khớp tuyệt đối hoặc chưa được business xác nhận.

Audit sơ bộ:
- `Sales` gần khớp `Order Item Product Price × Order Item Quantity` khi làm tròn 2 chữ số.
- `Order Item Total` so với `Sales - Order Item Discount`: có 4,613 mismatches ở precision 2 decimals; max absolute difference khoảng 0.01001355.
- `Order Item Discount` so với `Sales × Order Item Discount Rate`: có 11,175 mismatches ở precision 2 decimals.
- Không tái tính và ghi đè các cột này. Báo cáo discrepancy và giữ source values.

### Output Phase 3

- Order consistency report.
- Customer consistency report.
- Product consistency report.
- Shipping consistency report.
- Duplicate/equivalent columns report.
- Formula reconciliation report.
- Issue/decision log.

### Điều kiện hoàn thành

Có số lượng vi phạm cho từng quy tắc, nhận xét về tác động và quyết định rõ. Không tự sửa dữ liệu khi chưa có cơ sở.

### Kết quả thực tế đã xác nhận — 2026-11-26

- Notebook chạy từ đầu đến cuối, không có cell lỗi. Các comment trong hai cell kiểm tra mới dùng tiếng Việt không dấu.
- Order consistency: 65,752 đơn được kiểm tra trên 15 thuộc tính cấp đơn; không có thuộc tính nào bất nhất. Số dòng hàng/đơn từ 1 đến 5; median 3. Phân bố lần lượt: 19,850; 11,447; 11,398; 11,704; 11,353 đơn.
- Customer consistency: 20,652 khách hàng, 8 thuộc tính; không có mapping bất nhất.
- Product consistency: 118 sản phẩm, 8 thuộc tính; không có mapping bất nhất.
- Sáu cặp cột tương đương đã kiểm tra đều khớp trên 180,519 dòng: Customer Id/Order Customer Id; Product Card Id/Order Item Cardprod Id; Category Id/Product Category Id; Product Price/Order Item Product Price; Benefit per order/Order Profit Per Order; Sales per customer/Order Item Total.
- Shipping checks: 0 lỗi parse ngày; 0 ngày gửi trước ngày đặt; 0 chênh lệch giữa số ngày giao thực tế và calendar-day difference; 0 trường hợp `Late_delivery_risk` xung đột `Delivery Status`.
- Hai trạng thái hủy không đồng nghĩa: 1,367 đơn có `Order Status = CANCELED`; 2,855 đơn có `Delivery Status = Shipping canceled`. Có 1,488 đơn shipping-canceled nhưng Order Status khác CANCELED.
- Formula reconciliation ở 2 chữ số thập phân: `Sales` so với giá × số lượng có 0 mismatch; `Order Item Total` so với Sales − Discount có 4,613 mismatch (max chênh lệch tuyệt đối 0.010014); Discount so với Sales × Discount Rate có 11,175 mismatch (max chênh lệch tuyệt đối 9.999397). Giữ nguyên toàn bộ giá trị nguồn và ghi nhận công thức cần xác minh.
- Không sửa dữ liệu. Phase tiếp theo: Phase 4 — Data Standardization.

---

# Phase 4 — Data Standardization

**Trạng thái: HOÀN THÀNH ngày 2026-11-26.**

### Mục tiêu

Tạo bản dữ liệu đã chuẩn hóa, nhất quán về text, date, numeric types và biểu diễn missing; bảo toàn raw source.

### 4.1. Tạo working copy

- Giữ `df` hoặc một bản raw reference không thay đổi.
- Tạo `df_clean = df.copy()`.
- Mọi biến đổi áp dụng trên `df_clean`.
- Không ghi đè file raw.

### 4.2. Text standardization

- Xác định object/string columns.
- Trim whitespace ở đầu/cuối chuỗi.
- Chuyển chuỗi chỉ có whitespace thành missing nếu phù hợp.
- Không tự viết hoa/thường toàn bộ category/status nếu chưa có quy tắc được thống nhất.
- Không sửa chính tả tên thành phố, tên sản phẩm, category nếu không có mapping chuẩn đáng tin cậy.
- Ghi nhận số giá trị bị thay đổi bởi trim.

Audit sơ bộ về leading/trailing whitespace:
- `Category Name`: 1,475 rows.
- `Customer Street`: 1,829.
- `Department Name`: 362.
- `Order Region`: 17,925.
- `Product Image`: 886.
- `Product Name`: 1,774.
- Trim làm unique count của `Customer Street` giảm từ 7,458 xuống 6,953; các trường liệt kê khác không thay đổi unique count theo audit sơ bộ.

Phải kiểm tra lại bằng notebook trước khi dùng làm kết quả cuối.

### 4.3. Date standardization

Parse các trường ngày:
- `order date (DateOrders)`
- `shipping date (DateOrders)`

Format nguồn theo audit sơ bộ: `%m/%d/%Y %H:%M`.

Yêu cầu:
- Parse có `errors='coerce'` hoặc phương pháp tương đương có kiểm tra.
- Báo cáo số giá trị parse lỗi/NaT.
- Không âm thầm chuyển dữ liệu lỗi thành missing mà không ghi nhận.
- Chọn dtype datetime phù hợp; không tự gán timezone nếu nguồn không có timezone.
- Không thay đổi thời điểm gốc.

### 4.4. Numeric standardization

- Kiểm tra numeric columns đã được parse đúng.
- Các ID có thể đang là int; không dùng chúng như số đo liên tục.
- `Customer Zipcode`/`Order Zipcode` có thể là float do missing, nhưng về mặt ý nghĩa là mã bưu chính, không phải measure. Cần cân nhắc biểu diễn dạng nullable string/integer-preserving nếu không làm mất leading zero; không tự cast gây mất định dạng.
- Không chuyển binary flags sang boolean nếu làm khó đối chiếu schema mà chưa có lý do.
- Không làm tròn tiền hoặc quantity trong cleaned CSV trừ khi có yêu cầu; tránh mất precision.

### 4.5. Missing handling

Đưa ra quyết định cho từng cột:
- `Product Description`: 100% missing; giữ nguyên missing trong source-clean CSV nếu bảo toàn schema, loại khỏi analytical DW recommendation.
- `Order Zipcode`: 86.24% missing; không drop rows, giữ missing hoặc bỏ khỏi dimension phân tích tùy mục tiêu.
- `Customer Lname`: 8 missing; không tự điền.
- `Customer Zipcode`: 3 missing; không tự điền.
- Các missing khác (nếu có) phải được quyết định theo dữ liệu thực tế.

### 4.6. Duplicate handling

- Không drop duplicate `Order Id` vì order có nhiều items.
- Nếu exact duplicate toàn dòng bằng 0, ghi nhận không cần drop.
- Nếu phát hiện duplicate item key, phải điều tra trước khi xử lý.
- Không tự drop record chỉ vì dimension fields giống nhau.

### 4.7. Column naming

- Có thể đề xuất snake_case cho mô hình DW, nhưng không bắt buộc đổi tên 53 cột trong clean CSV.
- Nếu đổi tên, phải có mapping source name → standardized name để truy vết.
- Cân nhắc giữ nguyên tên gốc trong cleaned CSV để dễ đối chiếu data dictionary và nguồn.

### 4.8. Transformation log

Ghi lại tối thiểu:
- Column.
- Transformation.
- Rows affected.
- Before example / After example nếu phù hợp.
- Reason.
- Reversible? (Yes/No).
- Decision note.

### Output Phase 4

- `df_clean` trong notebook.
- Transformation log.
- Cleaned CSV sau khi validation đạt.

### Điều kiện hoàn thành

Mọi transformation có thể giải thích và truy vết. Không có thay đổi ngầm hoặc ghi đè raw.

### Kết quả thực tế đã xác nhận — 2026-11-26

- Tạo `df_clean` từ bản sao; giữ nguyên `df` và tạo snapshot để xác nhận raw không bị thay đổi.
- Trim text ở 22 cột dạng chuỗi; tổng cộng 24,251 giá trị có khoảng trắng đầu/cuối được chuẩn hóa. Không phát hiện chuỗi rỗng/whitespace-only.
- Parse hai cột ngày theo `%m/%d/%Y %H:%M`: 0 lỗi trên mỗi cột. Order date nằm trong 2015-01-01 đến 2018-01-31 23:38; shipping date từ 2015-01-03 đến 2018-02-06 22:14.
- Đọc lại `Customer Zipcode` và `Order Zipcode` dưới dạng string trực tiếp từ CSV raw để bảo toàn biểu diễn nguồn; không có leading zero trong các giá trị nguồn. Missing lần lượt là 3 và 155,679; giá trị số không khác với lần import ban đầu.
- Các cột số được giữ nguyên precision; không làm tròn hay tính lại measure. Mã bưu chính được chuyển sang nullable string vì là mã định danh.
- `df_clean` vẫn có 180,519 dòng × 53 cột, cùng thứ tự cột; kiểm tra snapshot xác nhận `df` không đổi. Chưa export CSV ở phase này.
- Bước tiếp theo: Phase 5 — Validation Before/After.

---

# Phase 5 — Validation Before/After

**Trạng thái: HOÀN THÀNH ngày 2026-11-26.**

### Mục tiêu

Chứng minh chuẩn hóa đúng và không làm hỏng dữ liệu.

### Công việc

So sánh raw (`df`) và clean (`df_clean`) trên:

1. Row count.
2. Column count.
3. Column names/order.
4. Missing counts/percentages.
5. Exact duplicates.
6. Primary/business key duplicates.
7. Data types.
8. Date parse failures.
9. Text whitespace.
10. Domain/range checks.
11. Consistency checks quan trọng.
12. Numeric summaries cho các measure quan trọng.

### Các invariant cần kiểm tra

- Không thay đổi row count nếu không có quyết định loại record được giải thích.
- Không mất cột ngoài quyết định được ghi nhận.
- `Order Item Id` vẫn unique nếu raw unique.
- `Order Id` vẫn được phép lặp.
- Không tự biến negative profit thành positive/zero.
- Không tự tính lại Sales/Discount/Profit.
- Các date fields parse được và date range không bị thay đổi ngoài dự kiến.
- Không làm mất missing values có chủ đích hoặc fill giá trị không có căn cứ.

### Before/After table

Tối thiểu:
- Rows.
- Columns.
- Missing cells.
- Exact duplicate rows.
- Duplicate `Order Item Id`.
- Date columns dtype.
- Text whitespace count ở các cột đã trim.
- Số lỗi domain.
- Số lỗi consistency.

### Output Phase 5

- Before/After summary.
- Validation pass/fail flags.
- Explanations for changes.
- List of unresolved issues.

### Điều kiện hoàn thành

Không có validation failure chưa được giải thích. Nếu có vấn đề, quay lại Phase 4 sửa transformation và chạy lại validation liên quan, không chạy lại toàn bộ profiling không cần thiết.

### Kết quả thực tế đã xác nhận — 2026-11-26

- Notebook chạy từ đầu đến cuối không lỗi; cả 16 kiểm tra tổng hợp đều PASS.
- Raw và clean đều có 180,519 dòng × 53 cột; tên/thứ tự cột được giữ nguyên.
- Tổng missing giữ nguyên 336,209; không cột nào thay đổi số missing. Exact duplicate = 0; duplicate `Order Item Id` = 0; repeated `Order Id` rows = 114,767 ở cả hai bản.
- Hai ngày có 0 parse failure và 0 khác biệt giá trị sau parse. Khoảng trắng đầu/cuối: 24,251 giá trị ở raw, 0 ở clean; chuỗi rỗng-only vẫn 0.
- Domain checks, order/customer/product consistency checks đều không có vi phạm ở clean. Sáu cặp cột tương đương vẫn khớp.
- Numeric measures được giữ nguyên chính xác; không làm tròn/tính lại. Có 33,784 giá trị lợi nhuận âm ở cả hai bản; tổng lợi nhuận cũng không đổi.
- Clean CSV chưa được xuất; export nằm ở Phase 7. Công thức có mismatch từ Phase 3 vẫn được giữ nguyên và cần giải thích trong báo cáo.
- Bước tiếp theo: Phase 6 — Data Warehouse Column Assessment & Recommendation.

---

# Phase 6 — Data Warehouse Column Assessment & Recommendation

**Trạng thái: HOÀN THÀNH ngày 2026-11-27.**

### Mục tiêu

Đề xuất các trường phù hợp để dùng trong mô hình phân tích/Data Warehouse. Đây là phần đánh giá và thiết kế đề xuất, không tự động xóa cột khỏi clean CSV.

### 6.1. Grain

Main dataset có grain **one row per order item** (mỗi dòng là một sản phẩm/line item thuộc một đơn hàng).

- `Order Item Id`: unique row identifier phù hợp làm key ở fact order item.
- `Order Id`: order-level identifier, lặp trên nhiều item rows.
- Khi đếm đơn hàng: dùng distinct count của `Order Id`.
- Khi phân tích delivery ở order grain: aggregate thành một row/order sau khi xác nhận các thuộc tính order-level nhất quán.
- Không cộng lặp các order-level measure trên mọi item rows nếu không hiểu grain.

### 6.2. Mô hình đề xuất

#### FactOrderItem

Các trường/measure gợi ý:
- Order Item Id.
- Order Id.
- Customer key/Customer Id.
- Product key/Product Card Id.
- Order Date key.
- Quantity.
- Sales.
- Discount.
- Discount Rate.
- Order Item Total.
- Benefit/Profit measure (phải giữ đúng định nghĩa nguồn và grain, không tự gọi là order-level total nếu chưa xác minh).

#### FactOrderDelivery (nếu cần phân tích delivery ở order grain)

Một row/order:
- Order Id.
- Customer Id.
- Order Date.
- Shipping Date.
- Shipping Mode.
- Delivery Status.
- Late_delivery_risk.
- Days for shipping (real).
- Days for shipment (scheduled).
- Order Status.
- Type.
- Market/destination attributes.

Chỉ tạo/đề xuất bảng này khi các order-level attributes đã được xác minh nhất quán. Không sum item-level financial values trong bảng này nếu chưa có định nghĩa.

#### Dimension tables

- `DimCustomer`: Customer Id, Segment, City, State, Country; Zipcode optional.
- `DimProduct`: Product Card Id, Product Name, Category Id/Name, Department Id/Name.
- `DimDate`: Date, Month, Quarter, Year; có role-playing usage cho Order Date và Shipping Date.
- `DimDestination`: Market, Order Region, Order Country, Order State, Order City; Order Zipcode optional do tỷ lệ missing cao.
- `DimShippingMode`: Shipping Mode.
- `DimOrderStatus`: Order Status.
- `DimDeliveryStatus`: Delivery Status.
- `DimTransactionType`: Type.

Có thể gộp/tách dimension theo mục tiêu triển khai thực tế; ghi rõ đây là recommendation.

### 6.3. Cột nên loại khỏi analytical model hoặc hạn chế sử dụng

Không xóa khỏi clean CSV chỉ dựa trên đánh giá này.

- `Customer Email`, `Customer Password`: thông tin nhạy cảm/không cần cho phân tích BI; email/password đều bị mask `XXXXXXXXX` theo audit sơ bộ. Không đưa vào analytical DW.
- `Customer Fname`, `Customer Lname`: PII, không cần nếu phân tích theo Customer Id/segment/địa lý; hạn chế sử dụng.
- `Customer Street`: địa chỉ chi tiết/PII; thường không cần cho dashboard BI.
- `Product Description`: 100% missing; không hữu ích trong dataset hiện tại.
- `Product Image`: URL hình ảnh, không phải measure/dimension phân tích thiết yếu.
- `Product Status`: toàn bộ 0 theo audit sơ bộ, không có sức phân biệt trong phiên bản data này.
- `Order Zipcode`: 86.24% missing; chỉ dùng nếu use case postal analysis chấp nhận mức thiếu.
- `Latitude`, `Longitude`: dictionary mô tả là store location; cần xác minh ý nghĩa và mục tiêu geographic analysis trước khi dùng.
- `Customer Zipcode`: chỉ thiếu 3 dòng nhưng không cần nếu dashboard không phân tích ở cấp postal code.

### 6.4. Các cột trùng thông tin

Audit sơ bộ xác định 6 cặp giống nhau row-by-row:
- `Benefit per order` = `Order Profit Per Order`.
- `Sales per customer` = `Order Item Total`.
- `Customer Id` = `Order Customer Id`.
- `Product Card Id` = `Order Item Cardprod Id`.
- `Category Id` = `Product Category Id`.
- `Product Price` = `Order Item Product Price`.

Trong DW có thể chọn một canonical field cho từng cặp để tránh redundancy, nhưng:
- Ghi rõ lựa chọn và source mapping.
- Không xóa các cột khỏi clean CSV mặc định.
- Đối chiếu lại equality trên file đang dùng.
- Đặc biệt không diễn giải tên `Benefit per order` hoặc `Sales per customer` vượt quá grain thực tế.

### Output Phase 6

- Column assessment table với:
  - Source column.
  - Proposed usage (Fact/Dimension/Exclude/Optional).
  - Keep/drop recommendation for DW.
  - Reason.
  - Sensitivity/PII note.
  - Missing/quality note.
- Star schema description/diagram (nếu hữu ích).
- Grain and key definitions.
- Aggregation cautions.

### Điều kiện hoàn thành

Mỗi cột có quyết định/nhóm đề xuất và lý do; grain, keys và nguy cơ double counting được giải thích.

### Kết quả thực tế đã xác nhận — 2026-11-27

- Notebook chạy từ đầu đến cuối không lỗi; bảng đánh giá bao phủ đủ 53/53 cột nguồn, gồm vai trò DW đề xuất, quyết định, lý do, số missing, ghi chú nhạy cảm và mức phủ từ điển.
- Sau khi trim khoảng trắng cuối và so tên không phân biệt hoa/thường, chỉ `Order Zipcode` không có mô tả tương ứng trong dictionary.
- Đề xuất hai fact table khác grain: `FactOrderItem` (một dòng/Order Item Id) và `FactOrderDelivery` (một dòng/Order Id); không nối/cộng hai fact nếu chưa thiết kế quan hệ tránh nhân bản.
- Đề xuất các dimension dùng chung: Date (hai role Order/Shipping), Customer, Product, Destination, Shipping Mode, Transaction Type, Order Status và Delivery Status.
- Đánh dấu PII/nhạy cảm để loại khỏi analytical DW; `Product Description` thiếu toàn bộ, `Product Status` hằng bằng 0, `Order Zipcode` thiếu 86.24%; Latitude/Longitude cần xác minh ý nghĩa.
- Sáu cặp cột trùng được ghi rõ để tránh đưa cả hai vào measures; các ratio/rate không được sum. Grain của profit fields cần xác minh trước khi tổng hợp.
- Đây là đề xuất thiết kế; không xóa cột khỏi clean source và không tạo database. Bước tiếp theo: Phase 7 — Export Deliverables.

---

# Phase 7 — Export Deliverables

**Trạng thái: HOÀN THÀNH ngày 2026-11-27.**

### 7.1. Clean CSV

Export:
`data/processed/DataCoSupplyChainDataset_clean.csv`

Yêu cầu:
- Dùng `df_clean`.
- Không ghi đè raw.
- Encoding rõ ràng, ưu tiên `utf-8-sig` nếu cần tương thích Excel.
- Ghi rõ row/column count sau export.
- Đọc lại file đã export để xác nhận có thể load và kích thước đúng.
- Không tự drop cột hoặc dòng không có quyết định.

### 7.2. Excel summary

Export:
`reports/DataCo_Preparation_Summary.xlsx`

Các sheet khuyến nghị:
- `Dataset_Overview`
- `Missing_Values`
- `Duplicates`
- `Outliers`
- `Domain_Checks`
- `Consistency_Checks`
- `Formula_Checks`
- `Standardization_Log`
- `Before_After`
- `DW_Column_Assessment`

Yêu cầu:
- Mỗi sheet có header rõ.
- Không để bảng trống mà không ghi lý do.
- Không tự điền số liệu ước lượng.
- Có thể format width/header/freeze panes cơ bản, không cần thiết kế phức tạp.

### 7.3. Notebook final

- Chạy từ đầu đến cuối không lỗi.
- Có Markdown heading mô tả từng phase.
- Có output thực tế.
- Không để cell debug thừa hoặc code thử nghiệm không cần thiết.
- Đường dẫn tương đối để project có thể chạy trên máy khác.
- Có ghi chú về unresolved business assumptions.

### Output Phase 7

Ba file chính: notebook, clean CSV, Excel summary.

### Điều kiện hoàn thành

Các file tồn tại đúng path, đọc lại được, nội dung khớp với kết quả notebook.

### Kết quả thực tế đã xác nhận — 2026-11-27

- Notebook có tiêu đề và Markdown heading cho Phase 0 đến Phase 7; chạy từ đầu đến cuối với 10 code cells, không có cell lỗi.
- Đã tạo `data/processed/DataCoSupplyChainDataset_clean.csv` (98,054,521 bytes) và `reports/DataCo_Preparation_Summary.xlsx` (21,474 bytes). File raw không bị ghi đè.
- Đọc lại clean CSV thành công: 180,519 × 53; đúng thứ tự 53 cột, 65,752 Order Id, 180,519 Order Item Id duy nhất, 336,209 ô missing và hai mã ZIP đọc dạng text.
- Workbook có đủ 10 sheet theo yêu cầu: Dataset_Overview, Missing_Values, Duplicates, Outliers, Domain_Checks, Consistency_Checks, Formula_Checks, Standardization_Log, Before_After, DW_Column_Assessment.
- 7/7 kiểm tra export PASS; workbook và CSV đã được đọc lại.
- Phase 8 đã hoàn tất ngày 2026-11-27; báo cáo mô tả được lưu tại `reports/DataCo_Data_Preparation_Report.md`.

---

# Phase 8 — Data Description / Final Report (1–2 pages)

**Trạng thái: HOÀN THÀNH ngày 2026-11-27.**

### Cấu trúc báo cáo

#### 1. Dataset Overview
- Dataset source/name.
- Number of rows/columns.
- Grain.
- Date coverage.
- Main entities: orders, order items, customers, products, shipping.

#### 2. Data Quality Assessment
- Missing values quan trọng.
- Duplicate results.
- Outlier observations.
- Domain/range issues.
- Consistency results.

#### 3. Data Preparation
- Text trimming.
- Date parsing.
- Numeric type handling.
- Missing treatment decisions.
- Duplicate handling.
- Những cột/giá trị giữ nguyên và lý do.

#### 4. Validation
- Before/After metrics.
- Row/column preservation.
- Date conversion success.
- Key uniqueness.
- Remaining limitations.

#### 5. Data Warehouse Recommendation
- Grain.
- Fact and dimension suggestions.
- Fields excluded/optional and reasons.
- PII handling.
- Double-counting caution.

### Quy tắc viết báo cáo

- Độ dài 1–2 trang.
- Viết dựa trên kết quả cuối cùng.
- Không nói “all data cleaned” nếu còn unresolved issues.
- Phân biệt xử lý thực sự đã làm với đề xuất cho DW.
- Không ghi rằng access logs đã join vào orders nếu không có key phù hợp.
- Nêu rõ hạn chế của dataset.

### Kết quả thực tế đã xác nhận — 2026-11-27

- Đã tạo `reports/DataCo_Data_Preparation_Report.md` bằng tiếng Việt, khoảng 690 từ, gồm đủ 4 phần: tổng quan, chất lượng/nhất quán, chuẩn hóa/xác thực, đề xuất DW/giới hạn.
- Báo cáo dùng số liệu từ notebook và nêu rõ các mismatch công thức, PII, missing, grain và các giả định chưa xác minh; không biến đề xuất thành kết quả triển khai.
- Có liên kết nguồn công bố gốc Mendeley Data. Nguồn tải thực tế vẫn cần nhóm xác nhận trước khi nộp báo cáo.
- Báo cáo đã được kiểm tra mã hóa UTF-8, không có ký tự thay thế/lỗi mã hóa; cell Phase 8 trong notebook xác thực và hiển thị báo cáo.
- Notebook chạy toàn bộ 11 code cells không lỗi; các deliverables Phase 7 vẫn được tạo lại và xác thực.
- Phase 0–8 của task Data Preparation đã hoàn thành. Các bước kế tiếp thuộc phần đồ án BI rộng hơn: nhóm xác nhận định nghĩa profit/mismatch và chốt DW trước khi triển khai SSIS/SSAS.

---

## 5. Các phát hiện dữ liệu đã biết cần agent lưu ý

Các con số dưới đây đến từ lần audit sơ bộ các file upload. Agent cần xác nhận lại trong notebook trước khi dùng làm kết quả cuối.

### 5.1. Main dataset

- 180,519 rows × 53 columns.
- 65,752 unique Order Id.
- 180,519 unique Order Item Id.
- 20,652 unique customers.
- 118 unique products.
- 51 unique Category Id, 50 Category Name.
- 11 departments.
- 5 markets: Africa, Europe, LATAM, Pacific Asia, USCA.
- 4 shipping modes: First Class, Same Day, Second Class, Standard Class.
- Order date range: 2015-01-01 00:00 đến 2018-01-31 23:38.
- Shipping date range: 2015-01-03 00:00 đến 2018-02-06 22:14.

### 5.2. Missing values

- Product Description: 180,519 missing (100%).
- Order Zipcode: 155,679 missing (86.24%).
- Customer Lname: 8 missing.
- Customer Zipcode: 3 missing.

### 5.3. Duplicate/grain

- Exact duplicate rows: 0 theo audit sơ bộ.
- Duplicate Order Item Id: 0.
- Order Id lặp là expected do order-item grain.
- Max 5 item lines per order; median 3.

### 5.4. Domain observations

- Không có price/sales/quantity <= 0 theo audit sơ bộ.
- Không có discount âm.
- Không có discount > sales.
- Discount rate trong [0,1].
- Không có shipping days âm.
- Late_delivery_risk chỉ 0/1.
- Product Status chỉ 0/1 nhưng all 0.
- Latitude/longitude trong miền hợp lệ.
- Negative profit xuất hiện ở 33,784 rows theo audit sơ bộ; không tự xóa.

### 5.5. Date and shipping

- Parse ngày bằng `%m/%d/%Y %H:%M` thành công toàn bộ rows.
- `Days for shipping (real)` bằng calendar date difference giữa shipping date và order date ở toàn bộ rows.
- Không dùng elapsed hours/24 để kết luận mismatch khi đề/nguồn định nghĩa theo calendar days.

### 5.6. Delivery/order status

- Order Status:
  - COMPLETE: 21,716
  - PENDING_PAYMENT: 14,382
  - PROCESSING: 7,901
  - PENDING: 7,321
  - CLOSED: 7,249
  - ON_HOLD: 3,624
  - SUSPECTED_FRAUD: 1,488
  - CANCELED: 1,367
  - PAYMENT_REVIEW: 704
- Delivery Status:
  - Late delivery: 36,048
  - Advance shipping: 15,127
  - Shipping on time: 11,722
  - Shipping canceled: 2,855
- `Late_delivery_risk = 1`: 36,048 rows/orders in audit, all with Late delivery.
- `Late_delivery_risk = 0`: 29,704, includes 2,855 Shipping canceled.
- Order Status CANCELED and Delivery Status Shipping canceled are not interchangeable.

### 5.7. Formula checks

- Sales approximately matches product price × quantity at 2 decimal rounding.
- Order Item Total vs Sales − Discount: 4,613 mismatches at 2 decimals, max absolute difference ~0.01001355.
- Order Item Discount vs Sales × Discount Rate: 11,175 mismatches at 2 decimals.
- Preserve original values; report differences.

### 5.8. Data dictionary

- 52 fields vs 53 main dataset columns.
- Capitalization difference in shipping date field.
- Order Zipcode missing dictionary description.

### 5.9. Access logs

- 469,977 rows × 8 columns.
- No missing values in audit sơ bộ.
- 3,249 exact duplicate rows.
- Date range 2017-09-01 06:00 to 2018-01-31 23:58.
- 76 products, 33 categories, 5 months, 24 hours, 6 departments, 3,340 IPs, 152 URLs.
- 132,920 URLs end with `/add_to_cart`.
- No Order Id/Customer Id; cannot directly link to order outcomes.

---

## 6. Cách làm việc với người dùng

### 6.1. Khi tiếp tục từ trạng thái hiện tại

Task Data Preparation đã hoàn tất các Phase 0–8. Trước khi đưa phần mô tả vào báo cáo nộp cuối, nhóm cần xác nhận nơi tải dataset thực tế và các định nghĩa nghiệp vụ còn mở; sau đó có thể bắt đầu triển khai kho dữ liệu/SSIS theo kế hoạch đồ án tổng thể.

### 6.2. Quy tắc hướng dẫn code

- Nói rõ cell mới hay cell hiện tại.
- Mỗi cell code phải chạy độc lập dựa trên biến đã tạo ở các cell trước.
- Không lặp import/load data nếu kernel còn biến.
- Nếu phải restart kernel, nói rõ chạy lại các cell nào và vì sao.
- Không yêu cầu người dùng tạo output file bằng thao tác ngoài nếu agent có thể tạo an toàn trong phạm vi đã được cho phép.
- Trước khi chạy destructive transformation, tạo copy `df_clean = df.copy()`.
- Sau mỗi phase, nói ngắn gọn: làm gì, kết quả cần xem, điều kiện sang phase sau.
- Nếu user hỏi chỉ mô tả kế hoạch, không đưa code và không yêu cầu thao tác.
- Nếu thiếu thông tin quan trọng, hỏi đúng một câu cụ thể; không đoán.

### 6.3. Terminal shell

Người dùng đang dùng **CMD**, không phải PowerShell. Nếu cần lệnh terminal:
- Kích hoạt venv trong CMD:
  ```cmd
  .venv\Scripts\activate.bat
  ```
- Không đưa lệnh PowerShell như `& ...Activate.ps1` cho CMD.
- Không nhầm file script với lệnh: phải chỉ rõ nhập lệnh vào Terminal, không click mở file.

### 6.4. Không lặp lại

- Không yêu cầu chạy lại `py -m venv .venv` nếu đã tạo.
- Không yêu cầu cài lại dependencies nếu đã cài thành công.
- Không yêu cầu load CSV lại nếu DataFrame còn trong kernel.
- Không yêu cầu chạy lại profiling nếu đã có output; chỉ tái chạy phần cần thiết khi cần xác minh hoặc kernel restart.

---

## 7. Definition of Done — Checklist cuối cùng

Task chỉ được xem là hoàn thành khi tất cả mục phù hợp với yêu cầu đề gốc đã đạt:

### Data assessment
- [ ] Dataset overview có rows/columns.
- [ ] Data types và column profile đầy đủ.
- [ ] Date range được xác định.
- [ ] Missing values được thống kê.
- [ ] Duplicates được kiểm tra đúng theo grain.
- [ ] Outliers được flag và diễn giải, không xóa tùy tiện.
- [ ] Domain/range checks được thực hiện.

### Consistency
- [ ] Order consistency được kiểm tra.
- [ ] Customer consistency được kiểm tra.
- [ ] Product consistency được kiểm tra.
- [ ] Shipping consistency được kiểm tra.
- [ ] Duplicate/equivalent columns được xác định.
- [ ] Formula mismatches được ghi nhận, không tự sửa.

### Standardization
- [ ] Text whitespace được xử lý có log.
- [ ] Date fields được parse và validation.
- [ ] Numeric types được kiểm tra.
- [ ] Missing treatment có lý do.
- [ ] Duplicate handling đúng grain.
- [ ] Raw data không bị ghi đè.

### Validation
- [ ] Before/After table.
- [ ] Row/column preservation được xác minh.
- [ ] Key uniqueness được xác minh.
- [ ] Remaining issues được ghi nhận.

### Data Warehouse recommendation
- [ ] Grain được nêu rõ.
- [ ] Fact/dimension được đề xuất.
- [ ] Cột keep/exclude/optional có lý do.
- [ ] PII được xem xét.
- [ ] Double counting được cảnh báo.

### Deliverables
- [ ] `DataCo_Data_Preparation.ipynb`
- [ ] `DataCoSupplyChainDataset_clean.csv`
- [ ] `DataCo_Preparation_Summary.xlsx`
- [ ] Báo cáo mô tả dữ liệu 1–2 trang
- [ ] Các output đọc lại được và khớp với notebook.

---

## 8. Cảnh báo quan trọng — Không được vi phạm

1. Dataset có grain order item, không phải order. Không được drop các dòng có `Order Id` trùng.
2. Không được drop toàn bộ rows có `Order Zipcode` missing.
3. Không được xóa negative profit chỉ vì giá trị âm.
4. Không được xem IQR flag là bằng chứng chắc chắn của data error.
5. Không được coi `Order Status = CANCELED` tương đương `Delivery Status = Shipping canceled`.
6. Không được cộng order-level measures trên item rows nếu chưa xử lý grain.
7. Không được tự tính lại các trường Sales/Discount/Profit dựa trên công thức chưa được xác nhận.
8. Không được join access logs với orders bằng IP hoặc product name rồi tuyên bố có conversion linkage.
9. Không được đưa email/password/street vào analytical model nếu không có nhu cầu rõ ràng; đây là dữ liệu cá nhân/nhạy cảm.
10. Không được xóa cột khỏi clean CSV chỉ vì không chọn dùng trong DW.
11. Không được ghi số liệu sơ bộ ở Section 5 như kết quả cuối nếu chưa xác nhận lại trên file đang chạy.
12. Chỉ tạo/cập nhật deliverables thuộc phạm vi task đã được người dùng yêu cầu hoặc cho phép; không tuyên bố hoàn thành nếu chưa tạo và kiểm tra thực tế.

---

**Kết thúc tài liệu.** Agent cần tiếp tục từ phase hiện tại bằng cách dùng output notebook có sẵn hoặc tự chạy các kiểm tra còn thiếu khi được cho phép. Chỉ hỏi người dùng khi thiếu thông tin nghiệp vụ/đầu vào không thể suy ra hoặc khi cần quyết định ngoài quyền đã cấp. Thực hiện tuần tự đến Definition of Done và cập nhật tài liệu này sau mỗi phase hoàn thành.
