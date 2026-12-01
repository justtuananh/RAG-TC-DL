import type { Actions } from "../../../store/useAppStore";
import { IcUpload } from "../../common/icons";
import { Block, Bullets, Note, SectionHead, Steps, Table, Ui } from "../parts";

export default function TaiLieu({ actions }: { actions: Actions }) {
  return (
    <>
      <SectionHead title="Nạp và quản lý tài liệu" audience={["technician", "admin"]}>
        Tài liệu nạp vào được bóc nội dung (kể cả công thức MathType / Equation Editor), chia đoạn và đưa vào kho tìm kiếm. Mọi người xem được; tải lên, xử lý,
        đổi tên và xoá dành cho kỹ thuật viên và quản trị.
      </SectionHead>

      <Block title="Tải lên và xử lý">
        <Steps>
          {[
            <>
              Mở <Ui>Tài liệu</Ui>, bấm <Ui>Tải lên</Ui> hoặc kéo thả tệp vào khung danh sách. Nhận tệp Word (.docx, .doc) và PDF (.pdf).
            </>,
            <>
              Bấm <Ui>Xử lý</Ui> trên dòng tài liệu vừa tải (hoặc trong menu ⋯ của dòng).
            </>,
            <>
              Chờ trạng thái chuyển từ <Ui>Đang xử lý …%</Ui> sang <Ui>Đã sẵn sàng</Ui>. Từ lúc này trợ lý trả lời được về tài liệu.
            </>,
            <>
              Tài liệu có công thức: vào tab <Ui>Công thức và phê duyệt</Ui> để rà soát (xem phần Công thức). Tài liệu nào cũng có bản tóm tắt nháp chờ duyệt.
            </>,
          ]}
        </Steps>
        <button
          onClick={() => actions.go("docs")}
          className="inline-flex h-10 w-fit items-center gap-2 rounded-[10px] bg-brand px-4 text-[15px] font-semibold text-white shadow-brand hover:bg-brand-dark"
        >
          <IcUpload size={16} /> Mở mục Tài liệu
        </button>
      </Block>

      <Block title="Trạng thái tài liệu">
        <Table
          head={["Trạng thái", "Ý nghĩa"]}
          rows={[
            ["Chưa xử lý", "Đã tải lên nhưng chưa bấm Xử lý; trợ lý chưa dùng."],
            ["Đang xử lý", "Đang bóc nội dung và đưa vào kho tìm kiếm."],
            ["Đã sẵn sàng", "Trợ lý đã dùng được để trả lời."],
            ["Lỗi xử lý", "Không xử lý được (tệp hỏng, sai định dạng). Kiểm tra tệp rồi tải lại, hoặc báo quản trị."],
            ["Đã thay thế", "Đã có phiên bản mới hơn của cùng số QTKĐ; vẫn xem được nhưng không dùng để trả lời."],
          ]}
        />
      </Block>

      <Block title="Phiên bản quy trình">
        <p>
          Mỗi số QTKĐ chỉ có một phiên bản được dùng để trả lời. Số quy trình được đọc từ đầu tài liệu, không phải từ tên tệp. Tải lên bản có năm ban hành mới
          hơn thì bản cũ chuyển sang <Ui>Đã thay thế</Ui> (cùng năm: bản xử lý sau thắng). Xoá bản đang dùng thì bản cũ gần nhất được dùng lại.
        </p>
      </Block>

      <Block title="Xem và thao tác với một tài liệu">
        <Bullets>
          {[
            <>
              Bấm tên tài liệu để mở. Các tab: <Ui>Tài liệu gốc</Ui> (hiển thị như Word/PDF), <Ui>Tóm tắt và phê duyệt</Ui>, <Ui>Công thức và phê duyệt</Ui>,{" "}
              <Ui>Tài liệu phê duyệt</Ui>.
            </>,
            <>
              Menu ⋯ trên dòng: <Ui>Xem tài liệu</Ui>, <Ui>Tải xuống</Ui> (đúng định dạng đã tải lên), <Ui>Đổi tên</Ui>, <Ui>Xoá tài liệu</Ui>.
            </>,
            <>Tìm theo tên, lọc theo trạng thái, chuyển giữa dạng bảng và dạng thẻ ở đầu danh sách.</>,
          ]}
        </Bullets>
        <Note kind="warn">Xoá hoặc thay tài liệu nguồn làm các công thức đã duyệt của nó hết hiệu lực; công thức của bản mới cần được rà soát lại.</Note>
      </Block>

      <Block title="Tóm tắt tài liệu">
        <Bullets>
          {[
            <>Sau khi xử lý, hệ thống tự viết bản tóm tắt nháp. Chỉ bản đã phê duyệt mới được dùng để trả lời câu hỏi “tài liệu này nói về gì”.</>,
            <>
              Kỹ thuật viên sửa nội dung trong tab <Ui>Tóm tắt và phê duyệt</Ui> rồi lưu, hoặc <Ui>Sinh lại bằng LLM</Ui>.
            </>,
            <>
              Con số trong tóm tắt không có trong tài liệu được liệt kê ở mục <Ui>Cần đối chiếu với tài liệu gốc trước khi phê duyệt</Ui>.
            </>,
            <>Người duyệt phê duyệt hoặc từ chối (từ chối và thu hồi cần ghi lý do). Tài liệu đổi nội dung thì tóm tắt trở lại thành nháp.</>,
          ]}
        </Bullets>
      </Block>

      <Block title="Tài liệu phê duyệt (bản đã ký)">
        <p>
          Tab <Ui>Tài liệu phê duyệt</Ui> lưu bản scan hoặc ảnh chụp của văn bản đã ký duyệt (PDF, PNG, JPG, WEBP) để tra cứu cùng tài liệu. Kỹ thuật viên,
          người duyệt và quản trị tải lên hoặc xoá được; mọi người xem được.
        </p>
      </Block>

      <Block wide title="Danh mục 877 (sổ đăng ký)">
        <p>
          Nút <Ui>Danh mục 877</Ui> ở trang Tài liệu quản lý các danh mục quy trình, năng lực kiểm định, năng lực hiệu chuẩn và chuẩn mẫu. Chatbot chỉ dùng bản
          đã duyệt.
        </p>
        <Steps>
          {[
            <>Kỹ thuật viên nạp tệp danh mục (.docx).</>,
            <>
              Đọc <Ui>Báo cáo khi nạp file</Ui>: <Ui>Lỗi</Ui> phải sửa tệp rồi nạp lại; <Ui>Cần xem</Ui> và <Ui>Ghi chú</Ui> để đối chiếu.
            </>,
            <>
              Xem <Ui>So với bản đang dùng</Ui> và <Ui>Đối chiếu với danh mục quy trình</Ui>, rồi người duyệt duyệt. Bản mới thành <Ui>Đang dùng</Ui>, bản cũ
              thành <Ui>Đã thay thế</Ui>.
            </>,
          ]}
        </Steps>
      </Block>
    </>
  );
}
