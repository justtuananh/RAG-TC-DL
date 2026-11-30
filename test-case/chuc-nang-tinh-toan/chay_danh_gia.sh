#!/usr/bin/env bash
# Chạy trọn một lượt đánh giá KB1 -> KB5 rồi LÀM SẠCH kho.
#
# Quy ước (chốt 2026-11-30): tài liệu và công thức test tải lên kho chỉ tồn tại trong lúc chạy.
# Xong lượt (kể cả khi bộ chạy lỗi giữa chừng) thì xoá tài liệu test khỏi hệ thống và công thức của
# chúng khỏi sổ công thức (có sao lưu sổ). Kết quả để phân tích nằm trong ket_qua/<lần chạy>/, không
# dựa vào dữ liệu còn trên hệ thống.
#
#   test-case/chuc-nang-tinh-toan/chay_danh_gia.sh                 # chạy + dọn
#   test-case/chuc-nang-tinh-toan/chay_danh_gia.sh --giu-du-lieu   # giữ lại dữ liệu để soi tay (nhớ dọn sau)
#   các tham số khác chuyển thẳng cho chay_tu_dong.py (vd --kb 1,2)
set -uo pipefail
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
DON=test-case/chuc-nang-tinh-toan/don_du_lieu.py
GIU=0
ARGS=()
for a in "$@"; do
  if [ "$a" = "--giu-du-lieu" ]; then GIU=1; else ARGS+=("$a"); fi
done

python3 "$DON" --thuc-hien   # lượt trước chưa dọn thì dọn trước, KB1 cần kho sạch
docker run --rm --network host -u "$(id -u):$(id -g)" -e HOME=/tmp \
  -v "$PWD:/repo:ro" -v "$PWD/test-case/chuc-nang-tinh-toan/ket_qua:/ket_qua" \
  qtkd-pw:local python /repo/test-case/chuc-nang-tinh-toan/06_ui_playwright/chay_tu_dong.py "${ARGS[@]}"
RC=$?

if [ "$GIU" = 1 ]; then
  echo "Giữ dữ liệu test trên hệ thống. Dọn sau bằng: python3 $DON --thuc-hien"
else
  python3 "$DON" --thuc-hien
fi
exit $RC
