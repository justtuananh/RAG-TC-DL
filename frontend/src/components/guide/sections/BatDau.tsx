import { Block, Bullets, Note, SectionHead, Table, Ui } from "../parts";

export default function BatDau() {
  return (
    <>
      <SectionHead title="Bắt đầu" audience={["all"]}>
        Trợ lý tra cứu quy trình kiểm định (QTKĐ) bằng tiếng Việt. Câu trả lời lấy nguyên văn từ tài liệu đã nạp và luôn kèm nguồn; phép tính chỉ dùng công thức
        đã được người duyệt phê duyệt. Hệ thống chạy nội bộ, dữ liệu không rời khỏi máy chủ.
      </SectionHead>

      <Block title="Đăng nhập">
        <p>
          Dùng tài khoản do quản trị viên cấp. Khi phiên đăng nhập hết hạn, hệ thống đưa về màn hình đăng nhập; đăng nhập lại là tiếp tục được. Đăng xuất ở menu
          tài khoản góc trên bên phải.
        </p>
      </Block>

      <Block title="Màn hình chính">
        <Bullets>
          {[
            <>
              <Ui>Trò chuyện</Ui>: hỏi đáp với trợ lý. Lịch sử hội thoại nằm ở thanh bên trái.
            </>,
            <>
              <Ui>Tài liệu</Ui>: danh sách tài liệu, tải lên, xem bản gốc, tóm tắt, công thức và bản phê duyệt của từng tài liệu.
            </>,
            <>
              <Ui>Hướng dẫn</Ui>: trang này.
            </>,
          ]}
        </Bullets>
      </Block>

      <Block wide title="Vai trò và việc được làm">
        <Table
          head={["Vai trò", "Được làm"]}
          rows={[
            ["Người xem", "Hỏi đáp, xem và tải tài liệu, xem công thức đã duyệt và tính thử."],
            [
              "Kỹ thuật viên",
              "Như người xem, thêm: tải lên, xử lý, đổi tên, xoá tài liệu; sửa bản nháp công thức và tóm tắt; bỏ qua công thức không cần tính; nạp danh mục 877; tải bản phê duyệt.",
            ],
            ["Người duyệt", "Như người xem, thêm: duyệt hoặc từ chối công thức, tóm tắt, danh mục 877; bỏ qua công thức không cần tính; tải bản phê duyệt."],
            ["Quản trị", "Mọi việc trên. Tài khoản mới do quản trị hệ thống tạo."],
          ]}
        />
        <Note>Nút nào không có ở màn hình của bạn là do vai trò chưa được làm việc đó. Cần thêm quyền thì liên hệ quản trị.</Note>
      </Block>
    </>
  );
}
