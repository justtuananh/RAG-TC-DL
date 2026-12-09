import type { FaqItem } from "../../types";

export const FAQS: FaqItem[] = [
  {
    q: "Trợ lý lấy thông tin từ đâu?",
    a: "Chỉ từ các tài liệu đã nạp vào hệ thống. Mỗi câu trả lời kèm số nguồn [1], [2]…; bấm vào để xem đúng đoạn trong tài liệu gốc.",
  },
  {
    q: "Làm sao biết câu trả lời có đáng tin không?",
    a: "Bấm số nguồn trong câu trả lời. Đoạn được dùng để trả lời được tô sáng trong tài liệu gốc, kèm mức độ liên quan. Công thức hiển thị đúng như tài liệu.",
  },
  {
    q: "Trợ lý trả lời “không tìm thấy” dù tôi chắc tài liệu có nội dung đó?",
    a: "Kiểm tra tài liệu đã ở trạng thái “Đã sẵn sàng” chưa. Nêu số QTKĐ hoặc tên thiết bị trong câu hỏi và dùng đúng từ của tài liệu. Tài liệu ở trạng thái “Đã thay thế” không được dùng để trả lời.",
  },
  {
    q: "Vì sao trợ lý không tính giúp tôi?",
    a: "Công thức cần dùng chưa được duyệt, hoặc câu hỏi chưa nêu đủ tên công thức (hoặc ký hiệu) và số liệu kèm đơn vị. Bật nút Tính toán cạnh ô nhập để trợ lý chắc chắn coi câu hỏi là phép tính. Xem phần Tính toán; công thức chưa duyệt cần được rà soát trong tab Công thức và phê duyệt.",
  },
  {
    q: "Công thức hiển thị khác với tài liệu gốc?",
    a: "Quản trị mở công thức → Chỉnh sửa → bước 1, so với tài liệu gốc và sửa trực tiếp. Công thức gốc vẫn được giữ để đối chiếu.",
  },
  {
    q: "Nút Duyệt bị mờ, không bấm được?",
    a: "Công thức chưa đủ 5 bước (xem mục “Cần bổ sung trước khi duyệt”), hoặc chưa tick “Tôi đã đối chiếu công thức với tài liệu gốc”, hoặc tài khoản không phải quản trị.",
  },
  {
    q: "Tài liệu báo “Lỗi xử lý”?",
    a: "Mở tệp trên máy để kiểm tra tệp không hỏng, đúng định dạng .docx, .doc hoặc .pdf, rồi tải lên lại. Vẫn lỗi thì báo quản trị kèm tên tệp.",
  },
  {
    q: "Cuộc trò chuyện có được lưu lại không?",
    a: "Có, ở thanh bên trái, trên trình duyệt của máy đang dùng. Bạn tìm, đổi tên, ghim hoặc xoá được; muốn lưu ra ngoài thì dùng Xuất hội thoại ra file.",
  },
  {
    q: "Tôi bị đưa về màn hình đăng nhập?",
    a: "Phiên đăng nhập đã hết hạn. Đăng nhập lại là tiếp tục được; lịch sử hội thoại vẫn còn.",
  },
];
