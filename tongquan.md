THỐNG NHẤT NỘI DUNG VÀ KẾ HOẠCH
ĐỒ ÁN NHÓM
Môn học: Các ứng dụng thông minh và hỗ trợ ra quyết định
Dataset: DataCo Smart Supply Chain for Big Data Analysis
Trạng thái: Đã chọn dataset; đang xác định phạm vi và chuẩn bị triển khai.
1. Mục đích của tài liệu
Tài liệu này giúp hai thành viên hiểu chung về đề tài, yêu cầu môn học, dữ liệu sử dụng, quy
trình triển khai, cách phân công và sản phẩm cần hoàn thành.
Đây là tài liệu định hướng và phối hợp công việc. Các nội dung về mô hình kho dữ liệu, câu
hỏi phân tích và thuật toán có thể được điều chỉnh khi triển khai, nhưng phải cập nhật vào
tài liệu chung để hai người cùng sử dụng một phương án.
Các phần đề xuất trong tài liệu chưa phải kết quả thực nghiệm. Nhóm chỉ ghi kết quả, số
liệu đánh giá mô hình và kết luận kinh doanh sau khi đã chạy và kiểm tra thực tế.
2. Yêu cầu chính thức của đồ án
Theo file BI Report requirements.docx, báo cáo cuối kỳ có tối đa 100 trang và phải trình
bày các phần sau:
Phần Nội dung cần đáp ứng
SSIS Mô tả quá trình lựa chọn và tích hợp dữ liệu vào kho dữ
liệu
Thiết kế kho dữ liệu và cube Mô tả schema dạng star/snowflake và quá trình xây dựng
cube
Phân tích thủ công và báo
cáo
Thực hiện 10 câu hỏi phân tích bằng SSAS và Power BI
MDX Thực hiện phân tích bằng ngôn ngữ MDX
Excel Thực hiện phân tích bằng PivotTable
Data mining Áp dụng 2 thuật toán
Nhóm cần nộp link Google Drive và chia sẻ quyền truy cập cho:
phungntk@uit.edu.vnCấu trúc thư mục nộp bài theo yêu cầu:
1. Report of final project: báo cáo ở cả định dạng DOCX và PDF.
2. Dataset: dữ liệu sử dụng trong đồ án.
3. SSIS project: project SSIS.
4. SSAS: project SSAS, file Power BI và file Excel.
5. Data mining: file Python và các tài liệu liên quan.
6. Videos: video minh họa, được ghi là phần bonus.
File yêu cầu không nêu deadline, tên hai thuật toán hoặc số trang cho từng chương. Nhóm
cần cập nhật những thông tin này nếu cô có hướng dẫn bổ sung trên lớp.
Phương án thực hiện của nhóm: sử dụng cùng một bộ 10 câu hỏi làm trục phân tích
xuyên suốt SSAS, MDX, Excel và Power BI để dễ đối chiếu kết quả. Đây là cách tổ chức
được đề xuất, không có nghĩa cô yêu cầu 40 câu hỏi khác nhau.
3. Đề tài và mục tiêu
3.1. Tên đề tài dự kiến
Xây dựng hệ thống Business Intelligence hỗ trợ phân tích bán hàng, hiệu quả giao
hàng và dự đoán nguy cơ giao hàng trễ từ dữ liệu DataCo.
3.2. Bài toán tổng quát
Dữ liệu DataCo chứa thông tin về khách hàng, sản phẩm, đơn hàng, giá trị bán hàng, lợi
nhuận và quá trình giao hàng.
Nhóm sử dụng dữ liệu này để giải quyết hai nhóm vấn đề:
● Phân tích lịch sử: hoạt động bán hàng và giao hàng diễn ra như thế nào, thị trường
hoặc nhóm sản phẩm nào cần được chú ý.
● Dự đoán: một đơn hàng mới có khả năng giao trễ hay không, dựa trên thông tin có
thể biết khi đặt hàng.
3.3. Mục tiêu cụ thể
1. Khảo sát và lựa chọn dữ liệu phù hợp.
2. Thiết kế kho dữ liệu phục vụ phân tích bán hàng và giao hàng.
3. Sử dụng SSIS để trích xuất, chuyển đổi và nạp dữ liệu.
4. Xây dựng cube bằng SSAS.
5. Trả lời 10 câu hỏi phân tích bằng các công cụ theo yêu cầu.
6. Áp dụng hai thuật toán cho cùng bài toán dự đoán giao hàng trễ.
7. So sánh kết quả và đề xuất hướng hỗ trợ ra quyết định.
8. Chuẩn bị đầy đủ báo cáo, project, dữ liệu và hướng dẫn chạy lại.
3.4. Người sử dụng kết quảĐối tượng sử dụng giả định gồm:
● Người quản lý bán hàng.
● Người quản lý vận chuyển.
● Người phụ trách thị trường hoặc khu vực.
● Người quản lý cần theo dõi kết quả hoạt động tổng thể.
Đồ án tập trung vào hệ thống phân tích dữ liệu và mô hình thử nghiệm. Website hoặc ứng
dụng vận hành thực tế chưa nằm trong phạm vi triển khai ban đầu.
4. Dữ liệu sử dụng
4.1. Nguồn dữ liệu
Tên bộ dữ liệu: DataCo SMART SUPPLY CHAIN FOR BIG DATA ANALYSIS.
Nguồn công bố gốc:
https://data.mendeley.com/datasets/8gx2fvg2k6/5
Nguồn Kaggle tham khảo:
https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-anal
ysis
Khi viết báo cáo, nhóm ghi rõ nguồn tải thực tế và trích dẫn bộ dữ liệu gốc.
4.2. Ba file đã có
File Nội dung Cách sử dụng
DataCoSupplyChainDataset.csv.zip Dữ liệu bán
hàng và
chuỗi cung
ứng
Dữ liệu chính của đồ án
DescriptionDataCoSupplyChain.csv Giải thích ý
nghĩa các
trường
Tra cứu khi thiết kế và phân
tích
tokenized_access_logs.csv.zip Nhật ký truy
cập website
Dữ liệu bổ sung, chưa đưa
vào phạm vi chính
Phạm vi ban đầu: tập trung vào file DataCoSupplyChainDataset.csv. Hai file còn lại
không cần được ghép vào dữ liệu chính chỉ vì chúng thuộc cùng bộ dataset.Đặc biệt, file access logs không có sẵn Order Id hoặc Customer Id như dữ liệu giao
dịch. Nhóm chưa có cơ sở để nối trực tiếp từng lượt truy cập với một khách hàng hoặc đơn
hàng.
4.3. Quy mô dữ liệu chính đã kiểm tra
Nội dung Số
lượng
Dòng dữ liệu 180.519
Cột 53
Đơn hàng khác nhau — Order Id 65.752
Mã dòng hàng khác nhau — Order Item
Id
180.519
Khách hàng khác nhau — Customer Id 20.652
Sản phẩm khác nhau — Product Card
Id
118
Danh mục — Category Id 51
Nhóm bộ phận — Department Id 11
Thị trường — Market 5
Phương thức giao hàng — Shipping
Mode
4
Thời gian đặt hàng trong dữ liệu: 01/01/2015–31/01/2018.
Thời gian gửi hàng trong dữ liệu: 03/01/2015–06/02/2018.
Đây là dữ liệu lịch sử. Khi trình bày kết quả, nhóm cần giới hạn nhận xét trong giai đoạn
được quan sát.
4.4. Đơn vị quan sát cần hiểu đúng
Mỗi dòng của file chính là một dòng hàng trong đơn hàng, không phải một đơn hàng
độc lập.
Ví dụ, một đơn có ba dòng sản phẩm sẽ xuất hiện ba lần với cùng Order Id, nhưng có ba
Order Item Id khác nhau.
Vì vậy:● Đếm số dòng dữ liệu sẽ cho số dòng hàng.
● Đếm đơn hàng phải dùng số Order Id khác nhau.
● Khi tính tỷ lệ giao trễ theo đơn, mỗi đơn chỉ được tính một lần.
● Khi xây dựng mô hình dự đoán theo đơn, cần tổng hợp dữ liệu về một dòng cho mỗi
đơn.
4.5. Thông tin giao hàng đã kiểm tra ở cấp đơn
Trạng thái Số
đơn
Late delivery 36.048
Advance shipping 15.127
Shipping on time 11.722
Shipping
canceled
2.855
Tổng 65.752
Các số trên là số đơn khác nhau, không phải số dòng hàng.
5. Các lưu ý về chất lượng và ý nghĩa dữ liệu
5.1. Giá trị thiếu
Một số vấn đề đã quan sát:
● Product Description thiếu ở toàn bộ 180.519 dòng.
● Order Zipcode thiếu ở 155.679 dòng.
● Customer Zipcode thiếu ở 3 dòng.
● Customer Lname thiếu ở 8 dòng.
● Chưa phát hiện dòng trùng hoàn toàn trong file chính.
Nhóm không xóa hàng loạt dữ liệu chỉ vì các cột mô tả hoặc mã bưu chính bị thiếu. Trước
tiên cần xác định cột đó có được sử dụng trong đồ án hay không.
Đề xuất ban đầu:
● Không sử dụng Product Description.
● Không sử dụng Order Zipcode làm thuộc tính bắt buộc.
● Không sử dụng họ tên, địa chỉ chi tiết, email hoặc mật khẩu cho mô hình dự đoán.
● Ghi lại quyết định giữ, loại hoặc xử lý từng nhóm cột.
5.2. Các cột trùng thông tinTrong file hiện tại, đã kiểm tra thấy:
Cặp cột Quan sát
Benefit per order và Order Profit
Per Order
Giá trị bằng nhau
Sales per customer và Order Item
Total
Giá trị bằng nhau
Customer Id và Order Customer Id Giá trị bằng nhau
Product Card Id và Order Item
Cardprod Id
Giá trị bằng nhau
Nhóm chọn một cột đại diện cho từng thông tin, giữ lại ánh xạ với tên nguồn và tránh cộng
hai cột tương đương thành một chỉ tiêu mới.
5.3. Tên cột không thay thế cho việc kiểm tra dữ liệu
Các tên như Sales per customer hoặc Order Profit Per Order có thể khiến
người đọc hiểu rằng giá trị đã được tổng hợp sẵn theo khách hàng hoặc đơn hàng.
Nhóm cần kiểm tra cách các giá trị xuất hiện ở từng dòng trước khi xác định phép tổng hợp.
Không suy luận mức dữ liệu chỉ từ tên cột.
File Description hiện mô tả 52 trường, trong khi file chính có 53 cột. Khi lập từ điển dữ liệu,
nhóm cần đối chiếu trực tiếp với file chính và bổ sung trường còn thiếu.
5.4. Kiểu dữ liệu và mã hóa
● Các mã định danh được xử lý như mã, không xem là đại lượng để cộng hoặc tính
trung bình.
● Ngày giờ phải được chuyển sang kiểu dữ liệu phù hợp.
● Mã bưu chính nên được lưu dưới dạng văn bản để giữ số 0 đầu nếu có.
● File chính đọc được bằng mã hóa cp1252; cần kiểm tra mã hóa khi nạp bằng SSIS.
● Không tự quy đổi đơn vị tiền tệ khi chưa có căn cứ. File hiện không có cột tiền tệ
riêng.
6. Quy trình triển khai tổng thể
Quy trình dự kiến:
1. Khảo sát dữ liệu và thống nhất câu hỏi.
2. Thiết kế kho dữ liệu.
3. Tạo cấu trúc bảng trong SQL Server.4. Dùng SSIS nạp dữ liệu nguồn vào staging.
5. Làm sạch và nạp dimension, fact.
6. Kiểm tra kho dữ liệu.
7. Xây dựng và xử lý cube SSAS.
8. Phân tích bằng Cube Browser, MDX và Excel.
9. Tạo báo cáo Power BI.
10. Chuẩn bị dữ liệu và chạy hai thuật toán data mining.
11. Tổng hợp phát hiện, viết báo cáo và hoàn thiện hồ sơ nộp.
Mọi công cụ phải dựa trên cùng quy tắc nghiệp vụ. Nếu thay đổi cách tính doanh số, số đơn
hoặc tỷ lệ giao trễ, nhóm cần cập nhật đồng thời ở cube, Excel, Power BI, Python và báo
cáo.
7. Thiết kế kho dữ liệu dự kiến
7.1. Nguyên tắc thiết kế
Đề xuất sử dụng các bảng dimension dùng chung và hai bảng fact có mức dữ liệu khác
nhau:
● Một bảng phục vụ phân tích dòng hàng và giá trị bán hàng.
● Một bảng phục vụ phân tích đơn hàng và giao hàng.
Mỗi bảng fact liên kết với các dimension theo dạng star. Việc dùng hai bảng fact giúp tránh
tính số ngày giao hàng hoặc số đơn nhiều lần vì một đơn có nhiều sản phẩm.
Đây là thiết kế đề xuất; sơ đồ và danh sách cột chi tiết sẽ được hoàn thiện trước khi tạo
package SSIS.
7.2. Các dimension dự kiến
Bảng Nội dung chính
DimDate Ngày, tháng, quý, năm, thứ trong tuần
DimCustomer Mã khách hàng, phân khúc và thông tin địa lý khách hàng cần
dùng
DimProduct Mã sản phẩm, tên sản phẩm, danh mục, bộ phận
DimDestination Thị trường, khu vực, quốc gia, bang và thành phố nhận hàng
DimShippingMod
e
Phương thức giao hàng
DimTransaction
Type
Loại giao dịch từ cột TypeDimOrderStatus Trạng thái đơn và trạng thái giao hàng
DimDate có thể được sử dụng với hai vai trò: ngày đặt hàng và ngày gửi hàng.
Thuộc tính danh mục và bộ phận được đưa vào DimProduct để giữ mô hình ban đầu dễ
triển khai.
7.3. Bảng fact dòng hàng
Tên dự kiến: FactOrderItem.
Mức dữ liệu: một dòng cho mỗi Order Item Id.
Nội dung chính:
● Mã đơn và mã dòng hàng.
● Khóa liên kết đến dimension.
● Số lượng sản phẩm.
● Giá trị bán trước chiết khấu.
● Giá trị chiết khấu.
● Giá trị dòng hàng sau chiết khấu.
● Lợi nhuận được ghi nhận trong dữ liệu.
● Bộ đếm dòng hàng.
Bảng này phục vụ các câu hỏi về sản phẩm, danh mục, doanh số và lợi nhuận.
7.4. Bảng fact đơn hàng và giao hàng
Tên dự kiến: FactOrderDelivery.
Mức dữ liệu: một dòng cho mỗi Order Id.
Nội dung chính:
● Mã đơn.
● Khóa ngày, khách hàng, nơi nhận, phương thức giao, loại giao dịch và trạng thái.
● Bộ đếm đơn hàng.
● Số ngày dự kiến.
● Số ngày thực tế.
● Cờ giao trễ.
● Cờ hủy giao hàng.
● Cờ đủ điều kiện tính tỷ lệ giao trễ.
Bảng này phục vụ số đơn, thời gian giao hàng, tỷ lệ giao trễ và tỷ lệ hủy giao hàng.
Một đơn có thể chứa nhiều sản phẩm, nên không gán tùy ý một sản phẩm duy nhất vào
bảng này. Phân tích giao trễ theo sản phẩm, nếu bổ sung, cần quy định riêng cách phân bổ.7.5. Nguyên tắc tổng hợp giữa hai bảng fact
● Không nối trực tiếp hai bảng fact rồi cộng số liệu mà chưa kiểm tra mức dữ liệu.
● Không cộng số tiền từ hai bảng nếu cùng một khoản đã được lưu ở cả hai nơi.
● Phân tích theo dimension chung phải có quan hệ hợp lệ trong cube.
● Bộ lọc sản phẩm không được tạo cảm giác rằng một chỉ tiêu giao hàng đã được
phân tích theo sản phẩm nếu bảng fact giao hàng chưa hỗ trợ quan hệ đó.
8. Thống nhất các chỉ tiêu phân tích
Chỉ tiêu Định nghĩa dự kiến
Số dòng hàng Số Order Item Id
Số đơn hàng Số Order Id khác nhau hoặc tổng bộ đếm ở bảng một
dòng/đơn
Số lượng sản phẩm Tổng Order Item Quantity
Giá trị bán trước chiết
khấu
Tổng Sales
Giá trị sau chiết khấu Tổng Order Item Total
Tổng chiết khấu Tổng Order Item Discount
Lợi nhuận Tổng cột lợi nhuận đại diện đã chọn
Tỷ suất lợi nhuận Tổng lợi nhuận / tổng giá trị sau chiết khấu
Giá trị đơn trung bình Tổng giá trị sau chiết khấu / số đơn trong cùng phạm vi
Số đơn giao trễ Số đơn có Late_delivery_risk = 1
Tỷ lệ giao trễ Số đơn giao trễ / số đơn không thuộc Shipping canceled
Tỷ lệ hủy giao hàng Số đơn có Delivery Status = Shipping canceled /
tổng số đơn
Các lưu ý:
● Tỷ suất lợi nhuận tổng thể được tính từ tổng tử số và tổng mẫu số, không lấy trung
bình đơn giản của tỷ suất từng dòng.
● Thời gian giao hàng trung bình phải tính ở cấp đơn.
● Shipping canceled không được diễn giải là giao đúng hạn chỉ vì
Late_delivery_risk = 0.
● Chỉ tiêu tài chính được gọi là giá trị bán hàng theo dữ liệu, chưa được xem là doanh
thu thực thu.● Báo cáo bán hàng chính dự kiến loại các đơn Shipping canceled; trang phân
tích trạng thái vẫn giữ đầy đủ các đơn.
● Mọi bảng và biểu đồ phải thể hiện rõ bộ lọc đang áp dụng.
9. Nội dung SSIS
SSIS chịu trách nhiệm tạo luồng dữ liệu có thể chạy lại.
Các công việc chính:
1. Tạo kết nối đến file CSV và SQL Server.
2. Nạp dữ liệu nguồn vào bảng staging.
3. Chuẩn hóa tên và kiểu dữ liệu.
4. Xử lý ngày giờ, khoảng trắng và giá trị thiếu.
5. Loại những cột không sử dụng khỏi lớp dữ liệu phân tích.
6. Tạo và nạp các dimension.
7. Tra cứu khóa dimension để nạp fact.
8. Tổng hợp về cấp đơn cho FactOrderDelivery.
9. Ghi nhận các dòng lỗi hoặc không ánh xạ được khóa.
10. Kiểm tra số dòng và tổng số liệu sau khi nạp.
Bằng chứng cần lưu:
● Control Flow.
● Các Data Flow quan trọng.
● Cấu hình xử lý tiêu biểu.
● Kết quả chạy package.
● Số dòng ở staging, dimension và fact.
● Kết quả kiểm tra khóa và đối chiếu tổng.
● Hướng dẫn thay đường dẫn, tên server và chạy lại.
Ảnh chụp cần thể hiện cấu hình hoặc kết quả có ý nghĩa, không cần chụp mọi thao tác bấm
nút.
10. Nội dung SSAS và OLAP
Đề xuất sử dụng SSAS Multidimensional để xây dựng cube và thực hiện MDX.
Các công việc chính:
1. Tạo Data Source.
2. Tạo Data Source View.
3. Tạo dimension và thiết lập khóa, tên hiển thị.
4. Tạo các measure group từ fact.
5. Thiết lập Dimension Usage.
6. Tạo phân cấp.
7. Tạo các chỉ tiêu tính toán.8. Deploy và Process.
9. Kiểm tra bằng Cube Browser.
10. Viết và kiểm tra MDX.
Phân cấp dự kiến:
● Thời gian: Năm → Quý → Tháng → Ngày.
● Sản phẩm: Bộ phận → Danh mục → Sản phẩm.
● Địa lý nhận hàng: Thị trường → Khu vực → Quốc gia → Bang → Thành phố.
Các thao tác OLAP cần minh họa trong tình huống cụ thể:
● Roll-up: tổng hợp ngày lên tháng hoặc năm.
● Drill-down: đi từ thị trường xuống quốc gia.
● Slice: chọn một năm.
● Dice: chọn đồng thời một khoảng thời gian, một số thị trường và phương thức giao
hàng.
● Pivot: đổi cách bố trí chiều để quan sát cùng số liệu.
11. Bộ 10 câu hỏi phân tích đề xuất
Mã Câu hỏi Chỉ tiêu chính Ý nghĩa hỗ trợ quyết
định
Q01 Giá trị bán hàng và lợi nhuận biến
động như thế nào theo tháng, quý,
năm?
Giá trị bán, lợi
nhuận
Theo dõi xu hướng và
thời điểm biến động
Q02 Thị trường và khu vực nào đóng góp
giá trị bán hàng, lợi nhuận lớn nhất?
Giá trị bán, lợi
nhuận, tỷ trọng
Xác định khu vực cần
ưu tiên theo dõi
Q03 Top 10 sản phẩm theo giá trị bán
hàng là gì, và lợi nhuận tương ứng
ra sao?
Giá trị bán, lợi
nhuận, số lượng
Phân biệt sản phẩm bán
nhiều với sản phẩm có
lợi nhuận tốt
Q04 Danh mục nào có giá trị bán cao
nhưng tỷ suất lợi nhuận thấp?
Giá trị bán, lợi
nhuận, tỷ suất
Gợi ý xem xét chiết
khấu hoặc chính sách
bán
Q05 Các phân khúc khách hàng khác
nhau như thế nào về giá trị bán, số
đơn và giá trị đơn trung bình?
Giá trị bán, số
đơn, giá trị đơn
trung bình
Hỗ trợ đánh giá từng
phân khúc
Q06 Mỗi phương thức giao hàng có bao
nhiêu đơn và thời gian giao trung
bình bao lâu?
Số đơn, số ngày
thực tế trung
bình
So sánh hiệu quả giao
hàngQ07 Tỷ lệ giao trễ khác nhau như thế nào
giữa các phương thức giao hàng?
Số đơn giao trễ,
số đơn hợp lệ, tỷ
lệ trễ
Nhận diện phương thức
cần kiểm tra
Q08 Khu vực hoặc quốc gia nào có tỷ lệ
giao trễ cao, xét cùng quy mô đơn
hàng?
Số đơn, tỷ lệ giao
trễ
Xác định điểm cần ưu
tiên cải thiện
Q09 Tỷ lệ giao trễ thay đổi như thế nào
theo tháng và có đi cùng biến động
số đơn không?
Số đơn, tỷ lệ giao
trễ theo tháng
Theo dõi biến động hiệu
quả vận chuyển
Q10 Tỷ lệ hủy giao hàng khác nhau như
thế nào giữa các loại giao dịch và thị
trường?
Số đơn hủy, tổng
số đơn, tỷ lệ hủy
Gợi ý phạm vi cần kiểm
tra thêm
Với Q08, không kết luận một quốc gia có hiệu quả kém chỉ vì tỷ lệ cao trên rất ít đơn. Nhóm
cần trình bày số đơn đi kèm và thống nhất ngưỡng quy mô khi xếp hạng.
Với Q10, giữ đúng tên gọi “hủy giao hàng” theo Delivery Status. Trạng thái CANCELED
trong Order Status và Shipping canceled không được mặc định là cùng một khái
niệm.
Cách trình bày mỗi câu hỏi
Mỗi câu nên có:
1. Câu hỏi và mục đích.
2. Dimension, measure và bộ lọc.
3. Cách thực hiện hoặc truy vấn.
4. Kết quả.
5. Nhận xét dựa trên số liệu.
6. Ý nghĩa hỗ trợ quyết định và giới hạn diễn giải.
Các công cụ phải cho kết quả tương ứng khi sử dụng cùng chỉ tiêu và bộ lọc.
12. Nội dung Power BI và Excel
12.1. Power BI
Đề xuất tổ chức thành ba trang:
Trang Câu hỏi Nội dung chính
Tổng quan bán hàng Q01, Q02, Q05 KPI, xu hướng, thị trường và phân khúcSản phẩm và lợi
nhuận
Q03, Q04 Top sản phẩm, danh mục, tỷ suất lợi
nhuận
Vận chuyển Q06–Q10 Thời gian giao, tỷ lệ trễ và hủy
Không bắt buộc tạo 10 trang cho 10 câu hỏi. Một trang có thể hỗ trợ nhiều câu nếu nhóm chỉ
rõ biểu đồ hoặc bảng nào trả lời từng câu.
Đề xuất kết nối báo cáo chính đến cube SSAS để giữ thống nhất chỉ tiêu. Power BI Desktop
hỗ trợ kết nối trực tiếp đến SSAS Multidimensional.
Mỗi trang cần có tiêu đề, đơn vị, chú giải và bộ lọc rõ ràng. Thiết kế ưu tiên đọc được số liệu
và trả lời câu hỏi.
12.2. Excel PivotTable
Đề xuất kết nối Excel đến cùng cube và lưu các PivotTable theo mã câu hỏi.
Cần thể hiện:
● Trường ở Rows, Columns, Values và Filters.
● Thao tác đổi chiều hoặc lọc dữ liệu.
● Kết quả đối chiếu với SSAS hoặc MDX.
● PivotChart nếu giúp diễn giải tốt hơn.
13. Nội dung data mining
13.1. Bài toán dự kiến
Dự đoán khả năng một đơn hàng giao trễ tại thời điểm đặt hàng.
Biến mục tiêu:
● Late_delivery_risk = 1: giao trễ.
● Late_delivery_risk = 0: không giao trễ trong tập đơn đủ điều kiện đánh giá.
Mỗi mẫu mô hình tương ứng với một đơn hàng.
Đề xuất loại các đơn Shipping canceled khỏi bài toán phân loại giao trễ. Theo dữ liệu
hiện tại, tập ứng viên còn 62.897 đơn trước các bước kiểm tra khác.
Việc loại đơn hủy áp dụng cho bài toán mining này; kho dữ liệu vẫn giữ đơn hủy để phân
tích trạng thái.
13.2. Hai thuật toán đề xuất
Thuật toán Vai tròLogistic
Regression
Mô hình phân loại cơ sở, dễ trình bày và đối chiếu
Random Forest Mô hình để khảo sát quan hệ phi tuyến và tương tác giữa các thuộc
tính
Cả hai giải quyết cùng mục tiêu và sử dụng cùng tập train/test để so sánh.
Đây là cặp thuật toán đề xuất, chưa phải lựa chọn đã được nhóm xác nhận. Nếu cô giới hạn
các thuật toán được sử dụng, nhóm cần đối chiếu trước khi triển khai.
13.3. Đầu vào có thể xem xét
Chỉ sử dụng thông tin có thể biết tại thời điểm đặt hàng:
● Phương thức giao hàng.
● Số ngày giao dự kiến.
● Loại giao dịch.
● Phân khúc khách hàng.
● Thị trường, khu vực hoặc quốc gia nhận hàng.
● Tháng, quý, thứ hoặc giờ đặt hàng.
● Tổng số lượng sản phẩm trong đơn.
● Số dòng hàng.
● Tổng giá trị trước chiết khấu.
● Tổng chiết khấu.
● Giá trị sau chiết khấu.
● Số sản phẩm hoặc danh mục khác nhau trong đơn.
Các đặc trưng tổng hợp theo đơn phải được tạo bằng quy tắc rõ ràng. Không chọn tùy ý sản
phẩm đầu tiên để đại diện cho đơn có nhiều sản phẩm.
13.4. Các cột không đưa vào đầu vào dự đoán
Cột hoặc nhóm thông tin Lý do
Delivery Status Trực tiếp thể hiện kết quả giao hàng
Days for shipping (real) Chỉ biết sau khi quá trình thực tế diễn ra
shipping date (DateOrders) Chưa có tại thời điểm đặt hàng
Late_delivery_risk Là nhãn cần dự đoán
Biến tính từ số ngày thực tế Có thể làm lộ kết quả
Trạng thái đơn cuối cùng Chưa xác nhận trạng thái này có sẵn tại thời điểm
dự đoánLợi nhuận thực tế Chưa có căn cứ về thời điểm thông tin này được
xác định
Mã đơn, mã dòng hàng, mã khách
hàng
Không sử dụng như đặc trưng số thông thường
Email, mật khẩu, họ tên, địa chỉ chi
tiết
Không cần thiết cho phạm vi mô hình
Một cột có thể hợp lệ trong báo cáo lịch sử nhưng không hợp lệ trong mô hình dự đoán
sớm.
13.5. Chia dữ liệu và tiền xử lý
Phương án đề xuất:
1. Tạo bảng một dòng cho mỗi đơn.
2. Lọc phạm vi mẫu đã thống nhất.
3. Chia train/test theo thời gian đặt hàng, ưu tiên khoảng 80% đơn cũ để train và 20%
đơn mới để test.
4. Kiểm tra không có cùng Order Id ở hai tập.
5. Khi thiết kế mốc thời gian, kiểm tra nhãn của các đơn train đã được quan sát trước
giai đoạn đánh giá.
6. Nếu cần chọn tham số, sử dụng phần validation bên trong train.
7. Học quy tắc điền thiếu, mã hóa và chuẩn hóa từ train.
8. Áp dụng các quy tắc đó lên validation/test.
9. Huấn luyện hai mô hình và đánh giá trên cùng test.
Không chuẩn hóa hoặc chọn biến dựa trên toàn bộ dữ liệu trước khi chia train/test.
Cách chia theo thời gian là đề xuất cho đồ án này, không mặc định sao chép cách chia ngẫu
nhiên trong bài thực hành Diabetes.
13.6. Đánh giá mô hình
Các kết quả cần có:
● Confusion matrix.
● Accuracy.
● Precision của nhãn giao trễ.
● Recall của nhãn giao trễ.
● F1-score.
● ROC-AUC nếu phù hợp.
● So sánh với cách dự đoán đơn giản theo nhãn chiếm đa số.
Trong bối cảnh phát hiện giao trễ, Recall cho biết mô hình nhận diện được bao nhiêu đơn
thực sự trễ. Precision cho biết trong các đơn bị cảnh báo, bao nhiêu đơn thực sự trễ.Nhóm không chỉ chọn mô hình theo Accuracy và không đặt trước một mức Accuracy phải
đạt.
13.7. Sản phẩm data mining
● Notebook thể hiện đầy đủ các bước và kết quả.
● File .py theo yêu cầu nộp.
● Quy tắc tạo dữ liệu cấp đơn.
● Danh sách đặc trưng được dùng và bị loại.
● Cách chia train/test.
● Thông tin tham số và môi trường.
● Bảng so sánh mô hình.
● Biểu đồ và nhận xét.
● File kết quả dự đoán nếu cần đối chiếu.
14. Sử dụng report mẫu và tài liệu lab
14.1. Report mẫu
Report mẫu sử dụng dữ liệu TMDB và thuộc môn Kho dữ liệu và OLAP.
Những phần có thể tham khảo:
● Cách giới thiệu dữ liệu.
● Cách trình bày dimension, fact và schema.
● Cách mô tả SSIS, SSAS.
● Cách tổ chức câu hỏi, truy vấn và nhận xét.
● Cách trình bày PivotTable, Power BI và data mining.
● Cách đánh số hình, bảng và mục.
Nhóm không sao chép schema, câu hỏi hoặc kết luận của dữ liệu phim sang DataCo.
File mẫu có 389 trang PDF, trong khi yêu cầu hiện tại giới hạn 100 trang. Vì vậy, nhóm tham
khảo cách tổ chức và mức bằng chứng cần thiết, không mô phỏng độ dài của file mẫu.
Các công cụ bổ sung trong mẫu, như Looker, chưa được đưa vào phạm vi vì file yêu cầu
hiện tại không bắt buộc.
14.2. Tài liệu lab
● Lab 1 hỗ trợ thao tác PivotTable, phân tích nhiều chiều và Power BI.
● Lab 2 cung cấp quy trình thực hành SSIS.
● Lab 3 cung cấp quy trình thực hành SSAS.
● Bài thực hành data mining hỗ trợ hiểu tiền xử lý, train/test, dự đoán và đánh giá.
Các kết quả lab đã có là tài liệu tham khảo thao tác. Nhóm vẫn cần thực hiện và lưu kết quả
riêng trên DataCo.Link demo SSIS:
https://drive.google.com/drive/folders/1ZPxLXd-J1qz_OJWlu_x7lJEGAh4hJblI?usp=drive_lin
k L
ink demo SSAS:
https://drive.google.com/drive/folders/1OEasYkbKTk-Bwg2EGOLXLrpJWGeDC0PV?usp=sh
aring
Slide lý thuyết là nguồn giải thích khái niệm. NotebookLM có thể hỗ trợ tra cứu, nhưng các
nội dung đưa vào báo cáo cần được đối chiếu với slide và kết quả triển khai.
15. Phân công hai thành viên
Tên A và B dưới đây là vai trò tạm thời, chưa gắn với người cụ thể.
Công việc Thành viên A Thành viên B
Khảo sát dữ liệu Kiểm tra khóa, quan hệ và
cấu trúc
Kiểm tra phân bố, giá trị thiếu và ý
nghĩa phân tích
Mục tiêu, câu hỏi,
chỉ tiêu
Cùng thống nhất Cùng thống nhất
Thiết kế kho dữ liệu Phụ trách chính Review theo nhu cầu báo cáo và
mining
SSIS Phụ trách chính Kiểm tra đầu ra và hỗ trợ đối chiếu
SSAS Phụ trách chính Kiểm tra dimension, measure và kết
quả
MDX Phụ trách Q01–Q05 Phụ trách Q06–Q10
Power BI Review số liệu Phụ trách chính
Excel PivotTable Review kết quả Phụ trách chính
Chuẩn bị dữ liệu
mining
Cùng xây dựng và kiểm tra Cùng xây dựng và kiểm tra
Logistic Regression Phụ trách chính Review
Random Forest Review Phụ trách chính
So sánh mô hình Cùng thực hiện Cùng thực hiện
Báo cáo Viết phần dữ liệu, thiết kế,
SSIS, SSAS
Viết phần phân tích, Power BI,
Excel, miningTích hợp và kiểm
tra nộp
Cùng thực hiện Cùng thực hiện
Nguyên tắc phối hợp
● Mỗi đầu việc có một người phụ trách chính và một người kiểm tra.
● Cả hai cần hiểu toàn bộ luồng dữ liệu và có thể giải thích các phần chính.
● Thành viên B có thể chuẩn bị câu hỏi, thiết kế báo cáo và khảo sát dữ liệu trong khi
A làm kho dữ liệu.
● Các bản báo cáo thử nghiệm trực tiếp từ CSV chỉ dùng để chuẩn bị; đầu ra cuối phải
thống nhất với kiến trúc và chỉ tiêu đã chọn.
● Không sửa độc lập hai bản khác nhau của cùng một file .pbix, Excel hoặc project
rồi ghi đè lên nhau.
● Mọi thay đổi về schema, quy tắc lọc, chỉ tiêu và đặc trưng mining cần được ghi vào
nhật ký quyết định.
16. Các mốc công việc và điều kiện hoàn thành
Chưa có deadline chính thức trong thông tin hiện tại. Nhóm có thể điền ngày sau khi xác
nhận lịch nộp.
Mốc Nội dung Điều kiện hoàn thành
M1 Thống nhất phạm vi Có tên đề tài, 10 câu hỏi, chỉ tiêu, hướng mining và phân
công
M2 Khảo sát và thiết kế Có từ điển dữ liệu, sơ đồ và quy tắc xử lý
M3 Hoàn thành SSIS Package chạy lại được; số dòng và tổng số liệu đã đối chiếu
M4 Hoàn thành SSAS Cube xử lý thành công; dimension và measure đúng
M5 Hoàn thành phân
tích
Có kết quả 10 câu hỏi, MDX, Excel và Power BI
M6 Hoàn thành mining Có hai mô hình, kết quả đánh giá và so sánh
M7 Hoàn thiện nộp bài Đủ file, báo cáo đúng giới hạn và kiểm tra quyền truy cập
Nhóm cần thử chạy tối thiểu một luồng nhỏ từ CSV đến cube và báo cáo sớm, trước khi mở
rộng toàn bộ thiết kế.
17. Cấu trúc báo cáo đề xuất
Phần Nội dungPhần đầu Bìa, mục lục, danh mục hình/bảng, phân công
Chương
1
Bài toán, mục tiêu, phạm vi và dữ liệu
Chương
2
Thiết kế kho dữ liệu và định nghĩa chỉ tiêu
Chương
3
Tích hợp dữ liệu bằng SSIS
Chương
4
Xây dựng cube SSAS
Chương
5
Mười câu hỏi phân tích, MDX, Excel và Power BI
Chương
6
Data mining với hai thuật toán
Chương
7
Kết luận, giới hạn và hướng phát triển
Phần
cuối
Tài liệu tham khảo và phụ lục cần thiết
Đề xuất hướng tới khoảng 80–95 trang để có khoảng dự phòng dưới giới hạn 100 trang.
Đây là mục tiêu tổ chức của nhóm, không phải số trang tối thiểu của môn.
Không dồn việc viết báo cáo đến cuối. Khi hoàn thành một phần, người phụ trách cần lưu
ngay cấu hình, kết quả và ảnh minh họa cần thiết.
18. Kiểm tra trước khi nộp
Dữ liệu và kho dữ liệu
● Giữ nguyên bản dữ liệu nguồn.
● Có nguồn trích dẫn và quy tắc xử lý.
● Phân biệt được số dòng hàng và số đơn.
● Khóa dimension không làm nhân bản fact.
● Bảng cấp đơn có một dòng cho mỗi Order Id.
● Tổng số liệu đã đối chiếu với nguồn.
● Có hướng dẫn chạy lại SSIS.
Phân tích
● Có đầy đủ nội dung theo yêu cầu.
● Cùng một câu hỏi cho kết quả tương ứng giữa các công cụ.● Tỷ lệ và trung bình dùng đúng mẫu số.
● Biểu đồ có tên, đơn vị và phạm vi lọc.
● Nhận xét dựa trên kết quả thực tế.
● Không diễn giải quan hệ quan sát được thành quan hệ nhân quả.
Data mining
● Có đúng hai thuật toán đã chọn.
● Hai mô hình dùng cùng cách đánh giá.
● Không đưa kết quả giao hàng thực tế vào đầu vào dự đoán sớm.
● Không để cùng đơn xuất hiện ở cả train và test.
● Tiền xử lý được học từ train.
● Có confusion matrix và bảng chỉ số.
● Có notebook, file Python và hướng dẫn chạy.
Hồ sơ nộp
● Báo cáo DOCX và PDF khớp nhau.
● Báo cáo không vượt 100 trang.
● Có dataset, project SSIS, project SSAS, Power BI, Excel và Python.
● Đường dẫn, cấu hình kết nối và phụ thuộc được hướng dẫn rõ.
● Link Drive có thể truy cập bằng quyền đã cấp cho email của cô.
● Cả hai thành viên đã kiểm tra bản nộp cuối.
19. Tình trạng hiện tại và việc làm tiếp theo
Đã xác nhận hoặc hoàn thành
● Nhóm có hai thành viên.
● Chọn DataCo làm dataset chính.
● Đã có ba file thuộc bộ dữ liệu.
● Đã kiểm tra cấu trúc và quy mô ban đầu.
● Đã xác định dữ liệu chính có 180.519 dòng hàng và 65.752 đơn.
● Đã có tài liệu yêu cầu, report mẫu và tài liệu lab để tham khảo.
Chưa có kết quả triển khai DataCo trong phiên làm việc hiện tại
● Chưa xác nhận đã hoàn thành kho dữ liệu DataCo.
● Chưa xác nhận đã hoàn thành package SSIS hoặc cube DataCo.
● Chưa có kết quả chính thức của 10 câu hỏi.
● Chưa có kết quả hai mô hình mining.
Việc tiếp theo
1. Hai thành viên đọc tài liệu và thống nhất phạm vi.
2. Gắn tên cụ thể vào vai trò A/B.3. Đối chiếu yêu cầu bổ sung của cô về thuật toán và deadline.
4. Kiểm tra môi trường SQL Server, SSIS, SSAS, Power BI và Excel hiện có.
5. Hoàn thiện từ điển dữ liệu và thiết kế bảng.
6. Triển khai luồng đầu tiên trên DataCo.Mục tiêu: Khảo sát và chuẩn hóa dataset DataCo, đồng thời ghi lại quy tắc xử lý để nhóm
sử dụng khi triển khai SSIS.
LINK DATASET: Dataset BI
Phạm vi dữ liệu
Xử lý DataCoSupplyChainDataset.csv, sử dụng
DescriptionDataCoSupplyChain.csv để tra cứu thuộc tính.
tokenized_access_logs.csv được giữ làm dữ liệu bổ sung, chưa đưa vào phạm vi vì
đồ án hiện tập trung vào bán hàng và giao hàng, chưa phân tích hành vi truy cập website.
Bản chuẩn hóa đầy đủ dùng để đối chiếu. Châu cần đề xuất thêm các cột phù hợp để đưa
vào kho, kèm lý do giữ hoặc loại. Kết quả bàn giao phục vụ phần mô tả, lựa chọn và tiền xử
lý dữ liệu trong report, đồng thời làm đầu vào cho bước triển khai SSIS.
Dữ liệu sử dụng:
● DataCoSupplyChainDataset.csv: dữ liệu chính.
● DescriptionDataCoSupplyChain.csv: tra cứu ý nghĩa các cột.
Nội dung thực hiện:
1. Khảo sát dữ liệu
○ Kiểm tra số dòng, số cột, kiểu dữ liệu và khoảng thời gian.
○ Thống kê giá trị thiếu, dữ liệu trùng và giá trị bất thường.
○ Phân biệt dòng hàng (Order Item Id) với đơn hàng (Order Id).
2. Kiểm tra tính nhất quán
○ Kiểm tra thông tin khách hàng, ngày đặt, phương thức giao và trạng thái
trong cùng đơn.
○ Kiểm tra thông tin sản phẩm theo mã sản phẩm.
○ Xác định các cột trùng thông tin và các trường hợp cần xem xét thêm.
3. Chuẩn hóa dữ liệu
○ Xử lý khoảng trắng, ô trống, kiểu số và ngày giờ.
○ Giữ mã bưu chính dưới dạng văn bản.
○ Giữ nguyên file nguồn; ghi lại từng quy tắc và số dòng bị ảnh hưởng.
○ Những trường hợp cần xóa dòng hoặc sửa giá trị nghiệp vụ phải trao đổi
trước. Lợi nhuận âm và đơn hủy có thể là dữ liệu hợp lệ.
4. Kiểm tra kết quả
○ Xuất CSV chuẩn hóa, giữ 53 cột nguồn để đối chiếu.
○ Đọc lại file và so sánh số dòng, số mã, tổng số lượng, giá trị bán, chiết khấu
và lợi nhuận trước/sau.
○ Giải thích mọi chênh lệch.
Kết quả bàn giao:File Nội dung
DataCo_Data_Preparation.ipynb Code và kết quả khảo sát, xử lý, kiểm tra;
chạy lại được từ file nguồn
DataCoSupplyChainDataset_clean.csv Dữ liệu đã chuẩn hóa
DataCo_Preparation_Summary.xlsx Khảo sát cột, quy tắc xử lý, kết quả đối
chiếu và vấn đề còn tồn tại
Nội dung cần chuẩn bị để đưa vào report
Sau khi xử lý, viết phần mô tả ngắn khoảng 1–2 trang, gồm:
1. Mô tả dataset: nguồn, số dòng/cột, thời gian dữ liệu, các nhóm thông tin chính; giải
thích mỗi dòng là một dòng hàng trong đơn.
2. Khảo sát chất lượng: thống kê giá trị thiếu, trùng, bất thường và thông tin không
nhất quán. Có số liệu hoặc bảng minh họa.
3. Quá trình xử lý: nêu vấn đề, cách xử lý và lý do lựa chọn; ghi rõ những trường hợp
giữ nguyên hoặc chưa giải quyết.
4. Kết quả sau xử lý: bảng đối chiếu trước/sau về số dòng, số mã và các tổng số liệu
quan trọng; giải thích chênh lệch nếu có.
5. Kết luận: dữ liệu đã được chuẩn hóa đến mức nào và còn điểm nào nhóm cần xử lý
khi thiết kế kho dữ liệu.
Nội dung viết dựa trên các bước đã thực hiện và kết quả chạy thực tế, có thể chỉnh sửa
để đưa trực tiếp vào báo cáo. Code đầy đủ nằm trong notebook; report chỉ trình bày phương
pháp, lý do và kết quả cần thiết.
Hoàn thành khi: code chạy lại được, dữ liệu đầu ra đã được kiểm tra và mọi thay đổi đều
có quy tắc, lý do rõ ràng.
