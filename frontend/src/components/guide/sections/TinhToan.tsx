import { Ask, Block, Bullets, Note, SectionHead, Steps, Table, Ui } from "../parts";

export default function TinhToan() {
  return (
    <>
      <SectionHead title="Tính toán" audience={["all"]}>
        Phép tính luôn do bộ tính của hệ thống thực hiện, không để AI tự tính nhẩm. Có hai loại: phép tính chung gõ thẳng trong chat, và tính theo công thức của
        tài liệu (chỉ công thức đã được duyệt).
      </SectionHead>

      <Block title="Nút Tính toán ở khung hỏi đáp">
        <p>
          Bấm <Ui>Tính toán</Ui> cạnh ô nhập câu hỏi khi bạn muốn trợ lý tính. Khi nút đang bật, câu hỏi chỉ đi qua bộ tính (phép tính chung và công thức đã
          duyệt), không cần chữ &ldquo;tính&rdquo; trong câu và không trả lời bằng nội dung tài liệu.
        </p>
        <Bullets
          items={[
            <Ask key="a">δmax = 0,2; δmin = 0,1. γ bằng bao nhiêu?</Ask>,
            <>Nút giữ trạng thái theo từng hội thoại; hội thoại mới bắt đầu ở chế độ thường. Câu hỏi gửi khi nút bật có nhãn Tính toán.</>,
            <>Không có công thức đã duyệt nào khớp: trợ lý nói rõ để bạn nêu lại đại lượng cần tính, hoặc chờ công thức được duyệt.</>,
            <>Tắt nút thì trợ lý trả lời như bình thường và vẫn tự nhận câu bắt đầu bằng &ldquo;Tính ...&rdquo;.</>,
          ]}
        />
      </Block>

      <Block title="Phép tính chung trong chat">
        <Table
          head={["Loại", "Ví dụ câu hỏi"]}
          rows={[
            ["Sai số tuyệt đối, tương đối", <Ask key="a">Giá trị chuẩn là 10,0 bar, áp kế chỉ 10,2 bar. Tính sai số tuyệt đối và sai số tương đối.</Ask>],
            ["Phần trăm của một giá trị", <Ask key="b">7 % của 150 bar là bao nhiêu?</Ask>],
            ["Quy đổi đơn vị", <Ask key="c">Quy đổi 700 bar sang MPa.</Ask>],
          ]}
        />
        <p>Đơn vị quy đổi được: Pa, kPa, MPa, bar; mm, m; mL, L; g, kg; s, min. Đổi giữa hai đại lượng khác loại (bar sang L) sẽ bị từ chối.</p>
      </Block>

      <Block title="Tính theo công thức của tài liệu (trong chat)">
        <p>
          Nêu tên công thức hoặc ký hiệu đại lượng và số liệu kèm đơn vị (ví dụ <Ask>δmax = 0,2 %; δmin = 0,1 %. Tính γ</Ask>). Trợ lý tìm công thức đã duyệt
          khớp, đọc số liệu nguyên văn từ câu hỏi và tính bằng bộ tính.
        </p>
        <Bullets
          items={[
            <Ask key="a">Tính sai số áp suất chỉnh đặt khi áp suất mở van 4,2 bar, áp suất chỉnh đặt 4 bar</Ask>,
            <>
              Thiếu số liệu: trợ lý hỏi lại đúng đại lượng còn thiếu. Nhập nhầm: <Ask>Nhầm, áp suất mở van là 4,4 bar, tính lại</Ask>
            </>,
            <>Sai đơn vị hoặc số nằm ngoài miền cho phép: trợ lý nêu lý do, không tính.</>,
            <>Kết quả kèm điều kiện áp dụng của công thức để bạn tự đối chiếu.</>,
          ]}
        />
        <Note kind="warn">
          Công thức chưa được duyệt không bao giờ được dùng để tính. Nếu trợ lý chỉ đường tới mục Công thức, nghĩa là công thức đó còn đang chờ rà soát. Tài
          khoản quản trị còn thấy danh sách công thức phù hợp đang chờ duyệt, mỗi công thức một link mở thẳng nó ở tab <Ui>Công thức và phê duyệt</Ui>; duyệt
          xong thì hỏi lại để tính.
        </Note>
      </Block>

      <Block title="Phiếu tính (khi quản trị bật)">
        <p>
          Với phiếu tính, trợ lý ghi lại &ldquo;Hiểu đề&rdquo;: số nào là đại lượng nào, kèm đơn vị, rồi mới tính. Nếu thiếu số hoặc chưa rõ số nào là đại lượng
          nào, trợ lý hỏi lại; bạn chỉ cần trả lời đúng phần còn thiếu ở câu kế tiếp. Với van an toàn và độ tụt áp của bàn tạo áp, câu trả lời có kết luận{" "}
          <Ui>Đạt</Ui> / <Ui>Không đạt</Ui> theo giới hạn trích từ tài liệu; không tìm được giới hạn thì chỉ nêu con số.
        </p>
        <Note kind="warn">
          Đại lượng có công thức riêng mà hệ thống chưa có phép tính đúng (ví dụ độ hồi trễ, độ đồng đều nhiệt độ) bị từ chối, không tính bằng phép gần giống.
          Nhãn <Ui>Công thức chưa duyệt (đã kiểm máy)</Ui> nghĩa là kết quả dùng công thức chưa có người duyệt: hãy đối chiếu với tài liệu trước khi dùng.
        </Note>
      </Block>

      <Block wide title="Tính thử trên trang Công thức">
        <Steps
          items={[
            <>
              <Ui>Tài liệu</Ui> → chọn tài liệu → tab <Ui>Công thức và phê duyệt</Ui>.
            </>,
            <>
              Lọc <Ui>Đã duyệt</Ui>, bấm vào công thức cần tính rồi bấm <Ui>Tính thử</Ui>.
            </>,
            <>
              Nhập số liệu và đơn vị cho từng đại lượng (đại lượng là một dãy số đo thì nhập các số cách nhau bằng dấu ;), tick xác nhận từng điều kiện áp dụng
              rồi xem kết quả.
            </>,
          ]}
        />
      </Block>
    </>
  );
}
