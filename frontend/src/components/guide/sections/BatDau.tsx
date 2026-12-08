import { ROLE_DUTIES, ROLE_LABEL, ROLES } from "../../../services/auth";
import { Block, Bullets, Note, SectionHead, Table, Ui } from "../parts";

export default function BatDau() {
  return (
    <>
      <SectionHead title="Bắt đầu" audience={["all"]}>
        Trợ lý tra cứu quy trình kiểm định (QTKĐ) bằng tiếng Việt. Câu trả lời lấy nguyên văn từ tài liệu đã nạp và luôn kèm nguồn; phép tính chỉ dùng công thức
        đã được quản trị phê duyệt. Hệ thống chạy nội bộ, dữ liệu không rời khỏi máy chủ.
      </SectionHead>

      <Block title="Đăng nhập">
        <p>
          Dùng tài khoản do quản trị viên cấp. Khi phiên đăng nhập hết hạn, hệ thống đưa về màn hình đăng nhập; đăng nhập lại là tiếp tục được. Đăng xuất ở menu
          tài khoản góc trên bên phải.
        </p>
      </Block>

      <Block title="Màn hình chính">
        <Bullets
          items={[
            <>
              <Ui>Trò chuyện</Ui>: hỏi đáp với trợ lý. Lịch sử hội thoại nằm ở thanh bên trái.
            </>,
            <>
              <Ui>Tài liệu</Ui>: danh sách tài liệu, tải lên, xem bản gốc, tóm tắt, công thức và bản phê duyệt của từng tài liệu.
            </>,
            <>
              <Ui>Hướng dẫn</Ui>: trang này.
            </>,
            <>
              <Ui>Quản trị</Ui> (chỉ quản trị): tạo tài khoản, gán vai trò, khoá tài khoản, đặt lại mật khẩu.
            </>,
          ]}
        />
      </Block>

      <Block wide title="Vai trò và việc được làm">
        <Table head={["Vai trò", "Được làm"]} rows={ROLES.map((role) => [ROLE_LABEL[role], ROLE_DUTIES[role]])} />
        <Note>Nút nào không có ở màn hình của bạn là do vai trò chưa được làm việc đó. Cần thêm quyền thì liên hệ quản trị.</Note>
      </Block>
    </>
  );
}
