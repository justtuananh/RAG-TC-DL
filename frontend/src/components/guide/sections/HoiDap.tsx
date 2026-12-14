import type { Actions } from "../../../store/useAppStore";
import { IcArrowDown, IcArrowRight } from "../../common/icons";
import { Ask, Block, Bullets, Mock, Note, SectionHead, Steps, Ui } from "../parts";

export default function HoiDap({ examples, actions }: { examples: string[]; actions: Actions }) {
  return (
    <>
      <SectionHead title="Hỏi đáp với chatbot" audience={["all"]}>
        Gõ câu hỏi như hỏi đồng nghiệp. Trợ lý tìm trong tài liệu đã nạp, trả lời ngắn gọn và đánh số nguồn [1], [2]… để bạn kiểm chứng.
      </SectionHead>

      <Block title="Đặt câu hỏi">
        <Steps
          items={[
            <>
              Mở <Ui>Trò chuyện</Ui>, gõ câu hỏi vào ô dưới cùng rồi nhấn <Ui>Enter</Ui> hoặc nút gửi.
            </>,
            <>Chờ trợ lý trả lời; các bước đang làm (tìm tài liệu, đọc, viết câu trả lời) hiện ngay trong khung chat.</>,
            <>Đọc câu trả lời và bấm số nguồn để đối chiếu với tài liệu gốc.</>,
          ]}
        />
      </Block>

      <Block title="Hỏi thế nào cho trúng">
        <Bullets
          items={[
            <>
              Nêu số quy trình hoặc tên thiết bị để khoanh đúng tài liệu: <Ask>Theo QTKĐ 1.005, chu kỳ kiểm định là bao lâu?</Ask>
            </>,
            <>
              Hỏi về một mục của tài liệu được trả nguyên văn mục đó: <Ask>Phạm vi áp dụng của QTKĐ 1.061</Ask>,{" "}
              <Ask>Phương tiện kiểm định của áp kế lò xo</Ask>, <Ask>Độ tụt áp là gì?</Ask>
            </>,
            <>
              Hỏi danh sách: <Ask>Những QTKĐ nào liên quan đến áp suất?</Ask>
            </>,
            <>
              So sánh: <Ask>So sánh điều kiện kiểm định của QTKĐ 1.005 và QTKĐ 1.061</Ask>
            </>,
            <>
              Hỏi tiếp trong cùng hội thoại, trợ lý nhớ các lượt trước: <Ask>Còn chu kỳ thì sao?</Ask>
            </>,
          ]}
        />
        <Note>Tên thiết bị dùng chung cho nhiều loại (ví dụ “áp kế pít tông”) sẽ được trả lời riêng cho từng loại. Muốn gọn, nêu rõ loại hoặc số QTKĐ.</Note>
      </Block>

      <Block wide title="Câu hỏi mẫu, bấm để hỏi ngay">
        <div className="flex flex-wrap gap-2">
          {examples.map((q) => (
            <button
              key={q}
              onClick={() => actions.askSample(q)}
              className="inline-flex items-center gap-2 rounded-[11px] border border-line bg-white px-3.5 py-2 text-left text-[15px] text-on-surface hover:border-brand hover:bg-primary-container hover:text-brand-dark"
            >
              <IcArrowRight size={15} className="shrink-0 text-brand" />
              {q}
            </button>
          ))}
          {!examples.length && <p>Chưa tải được câu hỏi mẫu.</p>}
        </div>
      </Block>

      <Block title="Nhãn của câu trả lời">
        <p>
          <Ui>Tra bảng đã duyệt</Ui>, <Ui>Công thức đã duyệt</Ui> và <Ui>Trích nguyên văn tài liệu</Ui> là nội dung đã có sẵn; <Ui>AI tổng hợp, cần đối chiếu</Ui>{" "}
          là câu do mô hình viết từ nguồn. Thấy câu trả lời sai, bấm <Ui>Báo sai</Ui> dưới câu đó để quản trị rà soát.
        </p>
      </Block>

      <Block title="Đọc và kiểm chứng nguồn">
        <p>
          Mỗi số [1], [2]… ứng với một đoạn trong tài liệu gốc. Bấm số để mở <Ui>Nguồn của câu trả lời</Ui> bên phải: đoạn được dùng để trả lời được tô sáng
          ngay trong mục của tài liệu, kèm mức độ liên quan. <Ui>Xem nguồn này</Ui> mở tài liệu gốc. Kéo mép khung để đổi độ rộng, <Ui>Ẩn nguồn</Ui> để thu lại.
        </p>
        <Mock caption="Bấm [1] trong câu trả lời → đoạn nguồn được tô sáng.">
          <div className="text-[15px] text-on-surface">
            …phải đạt <strong>≥ 3 phút</strong> ở 20&nbsp;°C{" "}
            <span className="rounded-md border border-line bg-primary-container px-1.5 text-[13px] font-bold text-brand-dark">[1]</span>
          </div>
          <div className="my-1.5 flex justify-center text-icon-muted">
            <IcArrowDown size={18} />
          </div>
          <div className="rounded-r-lg border-l-4 border-[#E0A100] bg-[#FFF6D6] px-3 py-2 font-serif text-[15px] text-on-surface">
            Thời gian quay tự do tối thiểu của pít tông áp kế chuẩn phải đạt ≥ 3 phút trong điều kiện chuẩn (20&nbsp;°C).
          </div>
        </Mock>
      </Block>

      <Block title="Khi trợ lý không trả lời được">
        <Bullets
          items={[
            <>
              <strong>“Không tìm thấy”</strong>: tài liệu đã nạp không có nội dung đó. Thử nêu số QTKĐ, dùng đúng từ trong tài liệu, hoặc kiểm tra tài liệu đã
              được nạp chưa.
            </>,
            <>
              <strong>Trợ lý hỏi lại</strong> với câu hỏi “… có đạt không?”: giới hạn nằm trong bảng có nhiều dòng, cần bạn cho thêm thông số (cấp chính xác,
              phạm vi đo…). Trả lời tiếp là đủ, không cần gõ lại cả câu.
            </>,
            <>Trợ lý chỉ kết luận đạt hay không đạt khi giới hạn có trong nguồn được trích.</>,
          ]}
        />
      </Block>

      <Block wide title="Lịch sử và thao tác với câu trả lời">
        <Bullets
          items={[
            <>
              <Ui>Hội thoại mới</Ui> ở thanh bên trái để bắt đầu chủ đề khác (câu hỏi mới không bị lẫn ngữ cảnh cũ).
            </>,
            <>Tìm, đổi tên, ghim hoặc xoá hội thoại ở thanh bên trái. Lịch sử lưu trên trình duyệt của máy đang dùng.</>,
            <>Dưới mỗi câu trả lời: sao chép, tạo lại câu trả lời, đánh giá hữu ích hoặc chưa đúng.</>,
            <>
              <Ui>Xuất hội thoại ra file</Ui> ở đầu khung chat: Word (.docx) để in, gửi; JSON để lưu dữ liệu thô.
            </>,
          ]}
        />
      </Block>
    </>
  );
}
