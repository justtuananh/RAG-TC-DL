import FormulaMath from "../../docs/formula/FormulaMath";
import { COLOR } from "../../../theme";
import { Block, Bullets, Mock, Note, SectionHead, Steps, Table, Ui } from "../parts";

const STEPS = [
  { title: "Công thức đúng như tài liệu", hint: "Sửa trực tiếp nếu hệ thống đọc sai." },
  { title: "Cách tính và đơn vị kết quả", hint: "Tên công thức, cách tính cho bộ tính, đơn vị của kết quả." },
  { title: "Ý nghĩa và đơn vị của từng đại lượng", hint: "Người tính nhìn vào đây để biết phải nhập số gì." },
  { title: "Điều kiện áp dụng", hint: "Một câu ngắn: khi nào được dùng công thức này." },
  { title: "Một ca kiểm tra", hint: "Một bộ số liệu và kết quả tính tay (hoặc ví dụ trong tài liệu)." },
];

function RowMock() {
  return (
    <div className="min-w-[440px] overflow-hidden rounded-[10px] border border-line text-[14px]">
      <div className="bg-surface-container-low px-3 py-1 text-[12.5px] font-semibold text-secondary">5.3 Kiểm tra đo lường · 2 công thức</div>
      {[
        { fid: "F001", latex: "\\bar{t}_k=\\frac{\\sum_{i=1}^{5}t_i}{5}", title: "Giá trị trung bình số đọc", tag: "" },
        { fid: "F003", latex: "\\bar{t}_k", title: "", tag: "chỉ là ký hiệu" },
      ].map((r) => (
        <div key={r.fid} className="grid grid-cols-[3rem_minmax(0,1fr)_minmax(0,1fr)_6.5rem_1rem] items-center gap-3 border-t border-line bg-white px-3 py-2">
          <strong className="text-brand">{r.fid}</strong>
          <span className="overflow-hidden whitespace-nowrap text-[17px]">
            <FormulaMath latex={r.latex} />
          </span>
          <span className="grid">
            {r.title && <span className="truncate font-medium text-on-surface">{r.title}</span>}
            <span className="text-[12.5px]" style={{ color: COLOR.warning }}>
              ● Chờ duyệt
            </span>
          </span>
          <span className="text-right">{r.tag && <span className="rounded-full border border-line px-2 text-[12px] text-secondary">{r.tag}</span>}</span>
          <span className="text-icon-muted">✕</span>
        </div>
      ))}
    </div>
  );
}

function ChecklistMock() {
  return (
    <ol className="grid gap-0.5 rounded-[10px] border px-3 py-2 text-[14px]" style={{ background: COLOR.warningBg, borderColor: COLOR.warningBorder }}>
      {STEPS.map((s, i) => {
        const done = i < 3;
        return (
          <li key={s.title} style={{ color: done ? COLOR.success : COLOR.warning }} className={done ? "font-medium" : undefined}>
            {done ? "✓" : "○"} Bước {i + 1}. {s.title}
          </li>
        );
      })}
    </ol>
  );
}

export default function CongThuc() {
  return (
    <>
      <SectionHead title="Công thức: rà soát, phê duyệt, sử dụng" audience={["technician", "approver"]}>
        Mỗi công thức bóc được từ tài liệu thành một bản nháp. Kỹ thuật viên hoàn thiện bản nháp qua 5 bước, người duyệt đối chiếu với tài liệu gốc rồi duyệt.
        Chỉ công thức đã duyệt mới dùng được để tính.
      </SectionHead>

      <Block title="Danh sách công thức">
        <p>
          <Ui>Tài liệu</Ui> → chọn tài liệu → tab <Ui>Công thức và phê duyệt</Ui>. Công thức được gom theo mục của tài liệu; mỗi dòng có mã, công thức, tên và
          trạng thái. Lọc theo trạng thái hoặc tìm theo mã, tên ở đầu danh sách.
        </p>
        <Mock caption="Dòng công thức: bấm vào dòng để mở, ✕ để bỏ qua công thức không cần tính.">
          <RowMock />
        </Mock>
        <Table
          head={["Trạng thái", "Ý nghĩa"]}
          rows={[
            ["Chờ duyệt", "Bản nháp, cần kỹ thuật viên hoàn thiện và người duyệt duyệt."],
            ["Đã duyệt", "Dùng được để tính thử và tính trong chat."],
            ["Đã từ chối / bỏ qua", "Người duyệt từ chối, hoặc công thức được bỏ qua vì không cần tính."],
            ["Nguồn hết hiệu lực", "Tài liệu nguồn đã bị xoá hoặc thay bằng phiên bản mới."],
          ]}
        />
      </Block>

      <Block title="Bỏ qua công thức không cần tính">
        <Bullets>
          {[
            <>
              Công thức chỉ là ký hiệu nhắc lại (không có dấu “=”) được gắn nhãn <Ui>chỉ là ký hiệu</Ui>.
            </>,
            <>
              Bấm ✕ cuối dòng, hoặc <Ui>✕ Bỏ qua công thức này</Ui> khi đang mở công thức. Bỏ qua nhiều cái một lần: menu ⋯ →{" "}
              <Ui>Bỏ qua các công thức chỉ là ký hiệu</Ui>.
            </>,
            <>
              Bỏ nhầm: lọc <Ui>Đã từ chối / bỏ qua</Ui>, mở công thức, bấm <Ui>Khôi phục để rà soát</Ui>.
            </>,
          ]}
        </Bullets>
      </Block>

      <Block wide title="Kỹ thuật viên: hoàn thiện bản nháp qua 5 bước">
        <p>
          Mở công thức, bấm <Ui>Chỉnh sửa</Ui>. Hệ thống đã tự điền những gì đọc được từ công thức và phần “trong đó” của tài liệu (biến, ý nghĩa, đơn vị, tên).
          Danh sách 5 bước ở đầu form cho biết còn thiếu gì; bước xong chuyển xanh, bấm vào một bước để nhảy tới đó.
        </p>
        <div className="grid items-start gap-4 xl:grid-cols-[minmax(0,2fr)_minmax(0,3fr)]">
          <Mock caption="Danh sách kiểm tra: 3 bước đã xong (xanh), còn bước 4 và 5.">
            <ChecklistMock />
          </Mock>
          <Table head={["Bước", "Cần làm"]} rows={STEPS.map((s, i) => [`${i + 1}. ${s.title}`, s.hint])} />
        </div>
        <Bullets>
          {[
            <>
              <strong>Sửa công thức</strong> (bước 1): bấm vào ô công thức và gõ như trong Word. Thanh mẫu có phân số, căn, chỉ số dưới, mũ, gạch trên, trị
              tuyệt đối, ngoặc, Σ/n…; <Ui>Bàn phím ký hiệu</Ui> có chữ Hy Lạp và các ký hiệu khác. Quen LaTeX thì dùng <Ui>Sửa dạng LaTeX</Ui>.
            </>,
            <>
              <Ui>Nhận diện lại</Ui> sau khi sửa công thức để hệ thống điền lại cách tính và biến. Phần bạn đã tự sửa không bị ghi đè.
            </>,
            <>
              Đơn vị không có trong danh sách: chọn <Ui>Khác (tự nhập)…</Ui> rồi gõ. Đơn vị tự nhập không quy đổi, chỉ khớp với chính nó khi tính.
            </>,
            <>
              Bấm <Ui>Lưu thay đổi</Ui>. Lưu được cả khi chưa đủ bước; chỉ duyệt được khi đủ 5 bước.
            </>,
          ]}
        </Bullets>
        <Note>Bản đã sửa công thức vẫn giữ công thức gốc của tài liệu để đối chiếu; màn hình hiện cả hai.</Note>
      </Block>

      <Block title="Người duyệt: duyệt hoặc từ chối">
        <Steps>
          {[
            <>
              Mở công thức <Ui>Chờ duyệt</Ui>, bấm <Ui>Mở tài liệu gốc</Ui> để đối chiếu công thức, tên, đơn vị, điều kiện.
            </>,
            <>
              Ghi nhận xét và căn cứ, tick <Ui>Tôi đã đối chiếu công thức với tài liệu gốc</Ui>.
            </>,
            <>
              Bấm <Ui>Duyệt</Ui>: máy chủ chạy lại ca kiểm tra, khớp mới chấp nhận. Hoặc <Ui>Từ chối</Ui> (bắt buộc ghi lý do).
            </>,
          ]}
        </Steps>
        <p>
          Nút Duyệt bị khoá khi còn mục trong <Ui>Cần bổ sung trước khi duyệt</Ui>: đọc danh sách đó, nhờ kỹ thuật viên hoàn thiện. Người duyệt được ghi bằng
          tài khoản đang đăng nhập.
        </p>
        <Note kind="warn">
          Sửa một công thức đã duyệt sẽ thu hồi phê duyệt, công thức phải được duyệt lại. Nhật ký duyệt không thay thế phê duyệt chuyên môn theo quy định.
        </Note>
      </Block>

      <Block title="Dùng công thức đã duyệt">
        <p>
          Công thức <Ui>Đã duyệt</Ui> có nút <Ui>Tính thử</Ui> và dùng được trong chat (“Tính … khi …”). Xem phần Tính toán.
        </p>
      </Block>
    </>
  );
}
