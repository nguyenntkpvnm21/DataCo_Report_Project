# DataCo Supply Chain — Khảo sát và chuẩn bị dữ liệu

## 1. Tổng quan dữ liệu

Đồ án sử dụng bộ dữ liệu **DataCo SMART SUPPLY CHAIN FOR BIG DATA ANALYSIS**. Trang công bố gốc được ghi nhận tại [Mendeley Data, phiên bản 5](https://data.mendeley.com/datasets/8gx2fvg2k6/5); báo cáo cuối cần nêu đúng nơi nhóm thực tế tải tệp. Phạm vi notebook này là CSV giao dịch chính và data dictionary, không ghép access logs vì không có khóa Order Id/Customer Id để nối tin cậy.

Tệp chính có **180.519 dòng và 53 cột** trong giai đoạn quan sát. Ngày đặt hàng từ **2015-01-01 00:00 đến 2018-01-31 23:38**; ngày gửi hàng từ **2015-01-03 00:00 đến 2018-02-06 22:14**. Mỗi dòng là một **order item**, không phải một đơn hàng: dữ liệu có **65.752 Order Id** và **180.519 Order Item Id**. Vì vậy, số đơn phải đếm Order Id khác nhau và phân tích giao hàng cần tính ở cấp đơn.

## 2. Chất lượng và nhất quán

Các missing chính: Product Description có **180.519 missing (100%)**; Order Zipcode có **155.679 (86,24%)**; Customer Lname có **8**; Customer Zipcode có **3**. Không có dòng trùng toàn bộ và Order Item Id không trùng. Order Id lặp là đặc tính đúng của grain order item. IQR gắn cờ một số giá trị cực trị, nhưng các cờ này không chứng minh lỗi và không được dùng làm lý do tự động loại dữ liệu. Các kiểm tra domain/range đã thực hiện không phát hiện vi phạm.

Các thuộc tính đã kiểm tra nhất quán trong từng đơn, khách hàng và sản phẩm. Ngày giao không trước ngày đặt; Days for shipping (real) khớp chênh lệch ngày lịch; Late_delivery_risk khớp Delivery Status. Sáu cặp cột tương đương khớp từng dòng. Tuy nhiên, các kiểm tra công thức có khác biệt: Sales so với giá × số lượng có **0 mismatch** sau làm tròn 2 chữ số; Order Item Total so với Sales − Discount có **4.613 mismatch**; Discount so với Sales × Discount Rate có **11.175 mismatch**. Các giá trị nguồn được giữ nguyên; công thức và ý nghĩa measure cần được xác minh trước khi thống nhất chỉ tiêu.

Order Status = CANCELED và Delivery Status = Shipping canceled là hai khái niệm riêng. Dữ liệu có **1.367** đơn trạng thái CANCELED và **2.855** đơn shipping-canceled; **1.488** đơn shipping-canceled có Order Status khác CANCELED.

## 3. Chuẩn hóa và xác thực

Bản làm việc được tạo riêng, giữ nguyên **180.519 dòng × 53 cột** và toàn bộ thứ tự cột nguồn. Đã trim **24.251** giá trị có khoảng trắng đầu/cuối; parse hai trường ngày với 0 lỗi; đọc hai mã bưu chính dạng text trực tiếp từ CSV raw. Missing không được tự điền; dòng/cột không bị xóa; measures không bị làm tròn hay tính lại. Có **33.784** giá trị lợi nhuận âm và toàn bộ được giữ nguyên.

Phase 5 có **16/16** kiểm tra PASS. Tổng missing trước/sau đều là **336.209**; khóa, ngày, domain, tính nhất quán và các measure đã đối chiếu. Clean CSV được lưu tại `data/processed/DataCoSupplyChainDataset_clean.csv`; workbook tổng hợp tại `reports/DataCo_Preparation_Summary.xlsx`.

## 4. Đề xuất cho kho dữ liệu và giới hạn

> Historical preparation proposal: the two-fact recommendation below predates the implemented Natural Keys model. The active warehouse has ten dimensions and one physical FactOrderItem; SSAS uses OrderDelivery as a DSV Named Query. Use docs/Source_to_Warehouse_Mapping.md for the current contract.


Đề xuất hai fact có grain khác nhau: **FactOrderItem** (một dòng/Order Item Id) cho lượng, giá trị bán, chiết khấu và sản phẩm; **FactOrderDelivery** (một dòng/Order Id) cho trạng thái, thời gian và nguy cơ giao trễ. Dimension có thể gồm Date (hai vai trò đặt/gửi hàng), Customer, Product, Destination, Shipping Mode, Transaction Type, Order Status và Delivery Status. Không nối hai fact hoặc phân bổ giao hàng theo sản phẩm nếu chưa có quy tắc để tránh nhân bản số liệu.

Không đưa email, password, tên và địa chỉ đường vào analytical DW. Product Description không có dữ liệu; Order Zipcode thiếu nhiều; Product Status chỉ có giá trị 0; ý nghĩa của Latitude/Longitude cần xác minh. Profit fields cần xác nhận grain trước khi cộng; rate/ratio không được cộng trực tiếp. Kết quả mô tả hoạt động lịch sử chỉ áp dụng trong giai đoạn dữ liệu quan sát và không chứng minh quan hệ nhân quả.
