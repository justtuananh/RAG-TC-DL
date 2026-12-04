"""Fine-tune Quyet-Small phân loại câu hỏi hai tầng (settings ``intent_model``).

Chạy ngoài tuyến: ``python -m intent_training.train`` huấn luyện, ``python -m intent_training.evaluate`` chấm trên
``data/test.jsonl`` (câu hỏi giữ riêng, không bao giờ vào tập huấn luyện). Runtime chỉ cần thư mục mô hình đã lưu
(``paths.intent_model_dir``) và ``query.intent_model``.
"""
