import type { ReactNode } from "react";
import { IcCpu, IcFile, IcHelp, IcInfo, IcMessage, IcSparkles } from "../common/icons";
import type { Audience } from "./parts";

export interface Part {
  id: string;
  title: string;
  desc: string;
  icon: ReactNode;
  audience: Audience[];
}

/** Các phần hướng dẫn; `id` dùng làm địa chỉ #huong-dan/<id> để màn hình khác link thẳng tới. */
export const PARTS: Part[] = [
  { id: "bat-dau", title: "Bắt đầu", desc: "Đăng nhập, màn hình, vai trò", icon: <IcInfo size={17} />, audience: ["all"] },
  { id: "hoi-dap", title: "Hỏi đáp với chatbot", desc: "Cách hỏi, đọc nguồn, lịch sử", icon: <IcMessage size={17} />, audience: ["all"] },
  { id: "tinh-toan", title: "Tính toán", desc: "Phép tính trong chat, tính thử", icon: <IcCpu size={17} />, audience: ["all"] },
  {
    id: "tai-lieu",
    title: "Nạp và quản lý tài liệu",
    desc: "Tải lên, xử lý, tóm tắt, danh mục 877",
    icon: <IcFile size={17} />,
    audience: ["technician", "admin"],
  },
  {
    id: "cong-thuc",
    title: "Công thức và phê duyệt",
    desc: "5 bước hoàn thiện, duyệt, bỏ qua",
    icon: <IcSparkles size={17} />,
    audience: ["technician", "approver"],
  },
  { id: "cau-hoi", title: "Câu hỏi thường gặp", desc: "Tình huống hay gặp, cách xử lý", icon: <IcHelp size={17} />, audience: ["all"] },
];

export const GUIDE_HASH = "#huong-dan/";
