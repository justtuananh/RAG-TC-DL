"""Schema dùng chung của backend.

1. Cấu hình: mô hình pydantic khớp từng mục của config/settings.yaml. Khóa lạ hoặc
   sai kiểu làm dừng ngay lúc nạp (extra="forbid"), không chạy với cấu hình hỏng.
2. Dữ liệu đi giữa các tầng: Chunk (ingestion → embedding / vectorstore).
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, SecretStr, model_validator

LlmRole = Literal["chat"]


def _blank_to_none(value: object) -> object:
    return None if isinstance(value, str) and not value.strip() else value


OptionalStr = Annotated[str | None, BeforeValidator(_blank_to_none)]
OptionalSecret = Annotated[SecretStr | None, BeforeValidator(_blank_to_none)]
Positive = Annotated[int, Field(gt=0)]
NonNegative = Annotated[int, Field(ge=0)]
PositiveFloat = Annotated[float, Field(gt=0)]
NonNegativeFloat = Annotated[float, Field(ge=0)]
Temperature = Annotated[float, Field(ge=0)]


class _Section(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class AppSettings(_Section):
    env: Literal["development", "production"]
    startup_checks: bool


class PathSettings(_Section):
    source_dir: Path
    markdown_dir: Path
    formula_registry_db: Path
    frontend_dist: Path
    approval_copies_dir: Path
    registry_dir: Path = Path(
        "registry_sources"
    )  # file danh mục 877 đã nạp (sổ đăng ký), không vào Qdrant
    intent_model_dir: Path = Path("models/quyet-qtkd")  # Quyet-Small đã fine-tune (intent_training)


class ServiceSettings(_Section):
    embedding_url: str
    rerank_url: str
    qdrant_url: str
    qdrant_api_key: OptionalSecret = None
    ollama_url: str


class EmbeddingModel(_Section):
    name: str
    vector_size: Positive


class RerankerModel(_Section):
    name: str
    max_length: Positive


class ModelSettings(_Section):
    embedding: EmbeddingModel
    reranker: RerankerModel
    llm_chat: str


class EmbeddingSettings(_Section):
    query_timeout_s: PositiveFloat
    batch_size: Positive
    batch_timeout_s: PositiveFloat


class VectorStoreSettings(_Section):
    collection: str
    upsert_batch: Positive


class ChunkingSettings(_Section):
    synth_section_chars: Positive
    max_table_rows: Positive
    table_group_rows: Positive
    # Trần ký tự một nhóm dòng bảng: giữ chunk con trong cửa sổ reranker (max_length token).
    table_group_chars: Positive = 1500


class RetrievalSettings(_Section):
    top_k: Positive
    top_n: Positive
    top_n_per_file: Positive
    rerank_pool: Positive
    # Câu hỏi không nêu thiết bị: lấy tốt nhất MỖI tài liệu (0 = tắt) để trả lời đủ các tài liệu.
    coverage_per_file: NonNegative = 0
    coverage_pool_per_file: Positive = 6
    coverage_max_sources: Positive = 10
    rrf_k: Positive
    rrf_weight_dense: NonNegativeFloat
    rrf_weight_bm25: NonNegativeFloat
    min_routed_candidates: NonNegative
    routed_alias_min_score: float = 0.0
    # Gắn mục con đánh số (6.3.2...) chứa đoạn khớp vào đường dẫn nguồn hiển thị.
    locate_subsection: bool = False
    subsection_title_chars: Positive = 120

    @model_validator(mode="after")
    def _not_both_weights_zero(self) -> RetrievalSettings:
        """Cả hai trọng số bằng 0 thì điểm RRF luôn 0, hoàn toàn mất thứ tự."""
        if self.rrf_weight_dense == 0 and self.rrf_weight_bm25 == 0:
            raise ValueError("rrf_weight_dense và rrf_weight_bm25 không được cùng bằng 0")
        return self


class RerankingSettings(_Section):
    timeout_s: PositiveFloat
    doc_cap_chars: Positive
    doc_back_chars: NonNegative
    # Chia lô khi gọi cross-encoder: GPU dùng chung nên một lô lớn dễ CUDA OOM (HTTP 500).
    batch_size: Positive = 8  # số cặp tối đa mỗi lần gọi (<= 32)
    batch_max_chars: Positive = 12000  # tổng ký tự document tối đa mỗi lô
    max_doc_chars: Positive = 1500  # cắt mỗi document trước khi gửi
    min_batch_pause_s: NonNegativeFloat = 0.0  # nghỉ giữa các lô


class ChatLlmSettings(_Section):
    timeout_s: PositiveFloat
    num_ctx: Positive
    max_new_tokens: Positive
    temperature: Temperature
    seed: int = 42  # cùng câu hỏi ra cùng câu trả lời (kèm temperature 0)
    keep_alive: str
    history_turns: NonNegative
    presence_penalty: float = 1.5
    think: bool = (
        False  # chế độ suy nghĩ của model (qwen3.5...); model không có chế độ này bỏ qua cờ
    )


class ContextSettings(_Section):
    chars_per_token: PositiveFloat
    prompt_reserve_tokens: Positive
    max_block_chars: Positive
    min_block_chars: Positive
    quote_anchors: Positive
    formula_line_slack: Positive
    linearize_tables: bool = True
    linearize_value_tables: bool = (
        True  # bảng tra giá trị không có cột TT -> dòng 'nhãn hàng: nhãn cột = giá trị'
    )
    long_table_rows: Annotated[int, Field(ge=0)] = (
        12  # bảng dài hơn: chỉ giữ dòng khớp từ khóa câu hỏi (0 = tắt)
    )
    source_abs_floor: Annotated[float, Field(ge=0)]
    source_rel_floor: Annotated[float, Field(ge=0, le=1)]


class RewriteSettings(_Section):
    """Viết lại câu hỏi tiếp theo thành câu độc lập (hội thoại nhiều lượt)."""

    enabled: bool = True
    max_history_turns: Positive = 2
    answer_chars: Positive = 300
    max_query_chars: Positive = 400
    num_predict: Positive = 120
    timeout_s: PositiveFloat = 30


class MultiDocumentSettings(_Section):
    """Câu hỏi không chỉ định một QTKĐ (chung chung hoặc nêu ≥ 2 QTKĐ): trả lời theo từng tài liệu."""

    enabled: bool = True
    extractive_enabled: bool = False
    evidence_per_document: Positive = 3
    evidence_candidates_per_source: Positive = 12
    evidence_max_candidates: Positive = 96
    evidence_min_score: Annotated[float, Field(ge=0, le=1)] = 0.35
    evidence_relative_floor: Annotated[float, Field(ge=0, le=1)] = 0.35
    # Bảng dài hơn mức này: mỗi dòng (kèm tiêu đề cột) là một đơn vị trích dẫn riêng.
    evidence_table_chars: Positive = 1500
    min_documents: Positive = 2  # ít hơn số tài liệu này thì trả lời một lượt như thường
    max_documents: Positive = 6  # trần số tài liệu xét bổ sung
    max_followups: Positive = 2  # trần số lượt hỏi riêng sau câu trả lời chung (giữ p95)
    max_followups_named: Positive = (
        4  # trần khi câu hỏi nêu rõ ≥ 2 QTKĐ (mọi tài liệu được nêu đều đáng hỏi)
    )
    min_followup_score: Annotated[float, Field(ge=0, le=1)] = (
        0.3  # câu chung: chỉ hỏi tài liệu có nguồn rerank_score ≥ mức này
    )
    time_budget_s: PositiveFloat = (
        6.0  # quá ngần này giây từ lúc bắt đầu sinh thì bỏ các lượt hỏi riêng còn lại
    )
    generic_device_words: tuple[
        str, ...
    ] = ()  # từ đầu tên thiết bị quá chung, không tính là nêu một loại thiết bị
    context_chars: Positive = 5000  # trần ngữ cảnh mỗi lượt (chỉ nguồn của một tài liệu)
    num_predict: Positive = 90  # trần token mỗi lượt hỏi riêng
    merge_identical: bool = True  # tài liệu cùng bộ số liệu gộp một dòng
    merge_max_chars: Positive = 80  # giá trị dùng ở dòng gộp dài hơn mức này thì không gộp
    grounding_min_coverage: Annotated[float, Field(ge=0, le=1)] = (
        0.6  # trích thay cho sinh: tỷ lệ từ khóa câu hỏi phải có trong đoạn trích
    )
    grounding_min_coverage_refusal: Annotated[float, Field(ge=0, le=1)] = (
        0.8  # trích thay cho câu từ chối: chặt hơn
    )
    grounding_absent_term_coverage: Annotated[float, Field(ge=0, le=1)] = (
        0.9  # có từ khóa vắng khỏi mọi nguồn thì cần phủ ≥ mức này
    )
    grounding_stop_words: tuple[
        str, ...
    ] = ()  # từ hỏi/từ chức năng không tính là từ khóa đối tượng


class NumberCheckSettings(_Section):
    """Kiểm số liệu trong câu trả lời so với nguồn; sinh lại khi có số không có trong nguồn."""

    enabled: bool = True
    max_regen: NonNegative = 1
    pair_mode: Literal["warn", "enforce"] = "warn"  # warn: cặp số-đơn vị lạ chỉ ghi log
    units: dict[str, list[str]] = Field(default_factory=dict)  # tên chuẩn -> các cách viết khác


class RequiredPointRule(_Section):
    """Ý bắt buộc của một loại câu hỏi (llm/required_points.py)."""

    question_pattern: str
    section_pattern: str
    phrase_patterns: list[str]


class CitationSettings(_Section):
    """Khối 'Nguồn:' dựng tất định từ các nguồn được [n] tham chiếu (llm/citations.py)."""

    enabled: bool = True
    min_keyword_len: Positive = 5  # từ khóa của câu trả lời: chữ có ít nhất N ký tự
    min_keyword_hits: Positive = (
        2  # số từ khóa tối thiểu có trong nguồn khi câu trả lời không có số
    )
    max_auto_sources: Positive = 1  # số nguồn tự gắn khi câu trả lời thiếu [n]


class LlmSettings(_Section):
    chat: ChatLlmSettings
    context: ContextSettings
    rewrite: RewriteSettings = Field(default_factory=RewriteSettings)
    number_check: NumberCheckSettings = Field(default_factory=NumberCheckSettings)
    required_points: list[RequiredPointRule] = Field(default_factory=list)  # [] = tắt
    citation: CitationSettings = Field(default_factory=CitationSettings)
    multi_document: MultiDocumentSettings = Field(default_factory=MultiDocumentSettings)

    @property
    def total_context_chars(self) -> int:
        """Trần tổng ký tự ngữ cảnh: phần num_ctx còn lại sau prompt (hệ thống + câu hỏi +
        lịch sử) VÀ câu trả lời, quy ra ký tự."""
        tokens = self.chat.num_ctx - self.context.prompt_reserve_tokens - self.chat.max_new_tokens
        return int(tokens * self.context.chars_per_token)


class IngestionSettings(_Section):
    soffice_bin: OptionalStr = None
    ruby_bin: OptionalStr = None
    convert_timeout_s: PositiveFloat
    max_upload_bytes: Positive
    marker_python: OptionalStr = None
    marker_device: Literal["cuda", "cpu"]
    marker_pages_per_run: Positive
    marker_memory_max_mb: NonNegative
    marker_threads: Positive


class DatabaseSettings(_Section):
    url: OptionalSecret = None
    host: str
    port: Positive
    name: str
    user: str
    password: SecretStr


class AuthSettings(_Section):
    enabled: bool
    jwt_secret_key: OptionalSecret = None
    jwt_algorithm: str
    jwt_expiration_hours: Positive


class ApiSettings(_Section):
    host: str
    port: Positive
    cors_origins: tuple[str, ...]


class PhieuSettings(_Section):
    """Phiếu tính (query/phieu): model lập phiếu JSON, mã tất định kiểm và tính. Mặc định tắt."""

    enabled: bool = False
    unreviewed_formulas: bool = False  # dùng công thức chưa duyệt đã qua kiểm máy
    num_predict: Positive = 700
    timeout_s: PositiveFloat = 30
    # từ gợi ý vai trò theo khoá biến, chỉ cho biến dễ tráo nhau (số chỉ / chuẩn)
    cues: dict[str, list[str]] = {
        "so_chi": ["chỉ", "đọc", "hiển thị", "đo được", "hiện"],
        "chuan": ["chuẩn", "giá trị thật", "thực tế", "giá trị đúng"],
        "pcd": ["chỉnh đặt", "đặt", "pcd"],
        "pm": ["mở", "pm"],
        "pmax": ["làm việc tối đa", "giới hạn", "tối đa"],
        "tut": ["tụt", "giảm", "sụt"],
    }


class CalcSettings(_Section):
    """Tính trong chat bằng công thức ĐÃ DUYỆT (formula_registry); công thức nháp không bao giờ được dùng."""

    enabled: bool = True
    intent_pattern: str = r"\b(tính|quy đổi|đổi sang|xác định|hiệu chỉnh|chuyển đổi)\b"
    max_formulas: Positive = 3
    min_variable_coverage: Annotated[float, Field(ge=0, le=1)] = 0.6
    # chỉ nêu tên công thức ("Tính hệ số biến thiên"): tỷ lệ từ của tên phải có trong câu hỏi để hỏi lại số liệu
    min_title_coverage: Annotated[float, Field(ge=0, le=1)] = 0.75
    # hỏi cách tính / công thức là gì: để RAG trích tài liệu, không hỏi lại số liệu
    explain_pattern: str = r"cách tính|công thức|như thế nào|thế nào|là gì|ý nghĩa|tại sao|vì sao"
    # "phương pháp xác định ..." không kèm số liệu: câu hỏi về tài liệu, không phải yêu cầu tính
    method_pattern: str = r"phương pháp|cách (tính|xác định)"
    # công thức tên chung chỉ dùng khi câu nêu mã tài liệu hoặc đủ tên công thức (không chen vào phép cơ bản)
    generic_title_pattern: str = r"trung bình|hồi quy|độ lệch chuẩn"
    # "X là bao nhiêu khi thu được 10,2; 10,3; ...": hỏi giá trị kèm ít nhất min_given_values số liệu cũng là câu tính
    value_question_pattern: str = r"\b(bao nhiêu|bằng mấy)\b"
    min_given_values: Positive = 2
    # "sai rồi / nhầm / tính lại với ...": ghép với câu tính trước, số liệu mới ghi đè, bộ tính tính lại
    recheck_pattern: str = r"\b(sai(?!\s+số)|nhầm|tính lại|sửa lại|sửa thành|đổi thành|thay bằng)\b"
    num_predict: Positive = 300
    timeout_s: PositiveFloat = 60
    convert_enabled: bool = (
        True  # câu quy đổi đơn vị thuần túy: trả lời tất định bằng bảng UNITS, không qua LLM
    )
    convert_verbs: str = (
        r"quy đổi|chuyển đổi|đổi|chuyển"  # động từ đứng trước "<số> <đv> sang <đv>"
    )
    extended_units: bool = False  # bảng đơn vị query/units.py (psi, mbar, kg/cm², °F, r/min...)
    phieu: PhieuSettings = PhieuSettings()


class ObjectScopeSettings(_Section):
    """Từ chối khi câu hỏi về quy trình/điều kiện kiểm định của một đối tượng không thuộc các QTKĐ trong kho."""

    enabled: bool = True
    trigger_pattern: str = (
        r"quy trình|trình tự|phép kiểm định|điều kiện|chu kỳ|phương pháp|yêu cầu|nội dung|thời hạn"
    )
    scope_section_pattern: str = (
        r"phạm vi áp dụng"  # mục nguồn nêu đối tượng được kiểm định (ngoài tiêu đề tài liệu)
    )
    generic_words: tuple[
        str, ...
    ] = ()  # từ chỉ loại chung ("thiết bị", "đo"...): không đủ để nhận diện đối tượng
    ignore_words: tuple[
        str, ...
    ] = ()  # từ chức năng/đại từ đứng sau "kiểm định" (này, lại, định kỳ...)
    stop_words: tuple[str, ...] = ()  # từ kết thúc cụm tên đối tượng (gồm, là, có, cần...)


class DocProfileSettings(_Section):
    """Trả lời tất định câu hỏi "tài liệu này để làm gì / nói về gì / gồm những mục nào" từ hồ sơ tài liệu.

    Mẫu so trên câu hỏi đã bỏ dấu, chữ thường. Câu khớp ``exclude_pattern`` (hỏi chu kỳ, sai số,
    điều kiện...) đi pipeline RAG như cũ dù có từ khoá ý định.
    """

    enabled: bool = True
    max_scope_chars: int = 1500
    max_documents: int = 3
    purpose_pattern: str = r"\b(?:de lam gi|dung de|dung cho|ap dung cho|pham vi ap dung)\b"
    overview_pattern: str = r"\b(?:noi ve (?:\w+ ){0,2}(?:gi|nao)|tom tat)\b"
    toc_pattern: str = r"\b(?:muc luc|gom (?:nhung|cac) (?:muc|phan) nao)\b"
    exclude_pattern: str = r"\b(?:chu ky|sai so|cong thuc|dieu kien)\b"


class FaqSettings(_Section):
    """Bộ câu hỏi - đáp án nạp sẵn (bảng có cột câu hỏi và cột đáp án): câu khớp thì trả đúng đáp án,
    trước RAG. Mẫu so trên tiêu đề cột đã bỏ dấu, chữ thường."""

    enabled: bool = True
    files: list[str] = Field(default_factory=list)  # Markdown của các bộ, đường dẫn từ gốc dự án
    min_score: Annotated[float, Field(ge=0, le=1)] = 0.8
    max_candidates: Positive = 30
    show_sources: bool = (
        True  # False: ẩn [1] và nguồn của câu trả lời từ bộ (tạm tắt, không xóa code)
    )
    answer_delay_s: Annotated[float, Field(ge=0)] = 0.0  # chờ trước khi trả lời (như đang tra cứu)
    stream_chunk_words: Positive = 3  # số từ mỗi lần hiện chữ
    stream_interval_s: Annotated[float, Field(ge=0)] = 0.0  # khoảng nghỉ giữa hai lần hiện chữ
    question_header_pattern: str = r"\bcau hoi\b"
    answer_header_pattern: str = r"\bdap an\b"


class KbSettings(_Section):
    """Bảng tri thức đã duyệt (query/kb_answer.py): câu hỏi thường gặp trả lời bằng câu mẫu, trước RAG."""

    enabled: bool = False
    source: Literal["db", "files"] = (
        "db"  # db: bảng kb_* trong PostgreSQL; files: đọc thẳng ``files``
    )
    files: list[str] = Field(default_factory=list)  # config/kb/*.json, đường dẫn từ gốc dự án
    reload_seconds: Annotated[int, Field(ge=1)] = 60  # đọc lại kho sau ngần này giây
    allow_draft: bool = False  # chỉ môi trường thử: dùng cả dòng nháp / chờ duyệt
    filler_words: list[str] = Field(default_factory=list)  # từ đệm được phép còn lại trong câu
    definition_patterns: list[str] = Field(default_factory=list)  # mẫu câu hỏi định nghĩa


class DocSectionsSettings(_Section):
    """Câu hỏi về một mục cấu trúc (phương tiện, điều kiện, chu kỳ, cơ quan, định nghĩa) của tài liệu chỉ
    đích danh: trả lời bằng nguyên văn mục đó. Mẫu so trên câu hỏi đã bỏ dấu, chữ thường."""

    enabled: bool = True
    max_documents: int = 3
    max_section_chars: int = 8000
    equipment_pattern: str = r"\bphuong tien kiem dinh\b"
    # Câu hỏi thời gian (để trong phòng bao lâu) nhắc tới phương tiện nhưng không hỏi danh mục phương tiện.
    equipment_exclude_pattern: str = r"\b(?:bao lau|thoi gian)\b"
    conditions_pattern: str = r"\bdieu kien kiem dinh\b"
    cycle_pattern: str = r"\bchu ky kiem dinh\b"
    agency_pattern: str = r"\bco quan bien soan\b"
    exclude_pattern: str = r"\b(?:tai sao|vi sao|cach tinh|tinh toan|cong thuc)\b"
    comparison_pattern: str = r"\b(?:so sanh|khac nhau)\b"
    max_fact_chars: int = 1500  # mục điều kiện dài hơn thì không đưa vào khối thông tin so sánh


class DocCatalogSettings(_Section):
    """Câu "những QTKĐ nào liên quan đến X": tìm X trong tên và phạm vi áp dụng của mọi tài liệu đã nạp."""

    enabled: bool = True
    question_pattern: str = r"\bnhung (?:qtkd|quy trinh) nao\b"
    topic_pattern: str = r"\b(?:lien quan (?:den|toi)|ap dung cho|dung cho|ve)\s+(.+)$"
    topic_prefix_pattern: str = r"^(?:cac |nhung )?(?:viec |thiet bi |phuong tien )?(?:do |co )?"
    max_documents: int = 10


class LimitClarifySettings(_Section):
    """Câu "có đạt không" mà giới hạn phải tra bảng theo thông số chưa nêu: hỏi lại thay vì kết luận.
    Mẫu so trên câu hỏi / tên bảng đã bỏ dấu, chữ thường."""

    enabled: bool = True
    question_pattern: str = r"\b(?:co dat|dat khong)\b"
    limit_pattern: str = r"\bsai so cho phep\b"
    max_tables: int = 8


class DocScope(_Section):
    """Một loại câu hỏi và nhóm tài liệu được tìm cho nó. Mẫu so trên chữ đã bỏ dấu, chữ thường.

    Tài liệu thuộc nhóm khi khớp MỘT trong các bộ chọn: tên tệp (``stem_pattern``), tên tài liệu trong
    hồ sơ (``title_pattern``) hoặc tên một mục cấp 1-2 (``section_pattern``). ``priority``: loại này thắng
    cả tên thiết bị router nhận ra ngoài nhóm ("thiết bị chuẩn mẫu áp kế píttông" chỉ tìm trong A_*).
    """

    name: str
    label: str = ""
    question_pattern: str
    stem_pattern: str = ""
    title_pattern: str = ""
    section_pattern: str = ""
    priority: bool = False


class DocScopesSettings(_Section):
    """Câu hỏi không nêu đích danh tài liệu: chỉ tìm trong nhóm tài liệu của loại câu hỏi."""

    enabled: bool = True
    fallback_min_score: float = 0.1  # nguồn tốt nhất trong nhóm dưới mức này thì tìm lại toàn kho
    # Câu liệt kê cả nhóm ("những thiết bị chuẩn mẫu nào có trong kho") trả lời tất định từ hồ sơ tài liệu;
    # câu có điều kiện lọc (exclude) để RAG chọn tài liệu khớp.
    list_pattern: str = r"\b(?:liet ke|danh sach|co bao nhieu)\b"
    list_exclude_pattern: str = r"\d"
    scopes: list[DocScope] = Field(default_factory=list)


class QuerySynonym(_Section):
    term: str
    adds: str


class RegistryAlias(_Section):
    """Tên gọi khác của một phương tiện / chuẩn trong sổ đăng ký: ``name`` là một đoạn tên (đã bỏ dấu)."""

    name: str
    aliases: list[str] = Field(default_factory=list)


class RegistrySettings(_Section):
    """Sổ đăng ký danh mục 877 (docs/KIEN_TRUC_DANH_MUC_877.md): tra trước mọi câu hỏi.

    Câu hỏi chung trả lời tất định từ bảng; câu hỏi sâu chỉ tìm trong tài liệu sổ đăng ký chỉ ra.
    Mẫu ``*_pattern`` so trên chữ đã bỏ dấu, chữ thường; riêng ``followup_pattern`` so trên chữ CÓ dấu
    (bỏ dấu thì "đó" trùng "đo"/"độ").
    """

    enabled: bool = True
    max_upload_mb: Positive = 20  # file danh mục tải lên lớn hơn thì từ chối
    cache_ttl_s: PositiveFloat = (
        60  # đọc lại bản đã duyệt sau khoảng này (duyệt từ tiến trình khác, CLI)
    )
    min_match_chars: Positive = 5  # tên khớp ngắn hơn (đã bỏ dấu và khoảng trắng) thì bỏ qua
    min_coverage: float = Field(
        default=0.5, ge=0, le=1
    )  # phần đầu tên khớp / độ dài tên, để ghim tài liệu
    fuzzy_min_ratio: float = Field(default=0.9, ge=0, le=1)  # khớp gần đúng khi gõ sai chính tả
    generic_words: list[str] = Field(
        default_factory=list
    )  # từ chung chung: phần khớp chỉ gồm chúng thì bỏ
    max_list: Positive = 40  # câu liệt kê dài hơn thì chỉ nêu số lượng + gợi ý thu hẹp
    fallback_min_score: NonNegativeFloat = (
        0.1  # tìm sâu trong tài liệu đã ghim mà điểm rerank thấp hơn: tìm toàn kho
    )
    followup_max_words: Positive = (
        10  # câu hỏi tiếp ngắn không nêu đối tượng thì dùng tiêu điểm lượt trước
    )
    general_patterns: dict[str, str] = Field(default_factory=dict)  # loại câu chung → mẫu
    deep_pattern: str = r"\b(?:cach|the nao|ra sao|dieu kien|cac buoc|cong thuc)\b"
    standard_pattern: str = r"\bchuan mau\b"
    # Câu hỏi về cái ĐƠN VỊ đang có (của đơn vị, bên mình, trong kho, trong danh mục): chỉ sổ đăng ký trả lời được,
    # nên không bao giờ bỏ qua sổ đăng ký dù bộ phân loại câu hỏi xếp nó vào nhóm khác.
    holdings_pattern: str = (
        r"\b(?:cua don vi|don vi (?:co|minh)|ben minh|trong kho|trong danh muc)\b"
    )
    procedure_pattern: str = r"\b(?:quy trinh|qtkd|qthc|dlvn|van ban)\b"
    followup_pattern: str = r"\b(?:đó|này|kia|trên|nó)\b|\bthứ\s+\d+\b"
    aliases: list[RegistryAlias] = Field(default_factory=list)


class IntentQuestion(_Section):
    """Một câu hỏi phân loại của Quyet: lời hỏi và nhãn → mô tả (``None`` khi nhãn không cần mô tả)."""

    instructions: str
    labels: dict[str, str | None]

    @model_validator(mode="after")
    def _two_labels(self) -> IntentQuestion:
        if not 2 <= len(self.labels) <= 10:
            raise ValueError("một câu hỏi phân loại Quyet cần từ 2 đến 10 nhãn")
        return self


class IntentModelSettings(_Section):
    """Quyet-Small đã fine-tune (``paths.intent_model_dir``) phân loại câu hỏi hai tầng, chạy CPU, không sinh văn bản.

    Tầng 1 ``group``: nhóm dữ liệu câu hỏi cần tra (văn bản / danh mục / tài liệu thiết bị / tính toán / khác).
    Tầng 2 ``types``: dạng câu hỏi trong từng nhóm; nhóm không có trong ``types`` thì không có tầng 2.
    Nhóm trong ``bypass_registry`` mà mô hình chắc từ ``min_confidence`` không bị sổ đăng ký 877 chặn lại.
    Đổi nhãn hay mô tả thì phải huấn luyện lại (``python -m intent_training.train``).
    Thiếu gói ``quyet`` hoặc thư mục mô hình thì tắt âm thầm: chat chạy như cũ.
    """

    enabled: bool = True
    base_model: str = "chinhnc/Quyet-1.0-Small"  # mô hình gốc để fine-tune
    min_confidence: float = Field(default=0.6, ge=0, le=1)
    group: IntentQuestion
    types: dict[str, IntentQuestion] = Field(default_factory=dict)
    bypass_registry: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def _known_groups(self) -> IntentModelSettings:
        unknown = (set(self.types) | set(self.bypass_registry)) - set(self.group.labels)
        if unknown:
            raise ValueError(f"intent_model: nhóm không có trong group.labels: {sorted(unknown)}")
        return self


class DocSummarySettings(_Section):
    """Bản tóm tắt tài liệu do LLM viết lúc nạp; chat chỉ dùng bản người duyệt đã phê duyệt.

    ``max_input_chars`` + câu trả lời phải nằm trong ``llm.chat.num_ctx`` (2,5 ký tự/token).
    """

    enabled: bool = True
    generate_on_ingest: bool = True
    use_in_chat: bool = True
    max_input_chars: int = 14000
    max_new_tokens: int = 700
    timeout_s: float = 600


class RouteLogSettings(_Section):
    """Nhật ký định tuyến chat: ``keep_days`` ngày rồi xóa; ``store_question`` tắt thì không lưu câu hỏi."""

    enabled: bool = True
    keep_days: int = Field(default=180, ge=1)
    store_question: bool = True


class RoutingSettings(_Section):
    log: RouteLogSettings = RouteLogSettings()


class Settings(_Section):
    app: AppSettings
    routing: RoutingSettings = RoutingSettings()
    paths: PathSettings
    services: ServiceSettings
    models: ModelSettings
    embedding: EmbeddingSettings
    vectorstore: VectorStoreSettings
    chunking: ChunkingSettings
    retrieval: RetrievalSettings
    reranking: RerankingSettings
    llm: LlmSettings
    ingestion: IngestionSettings
    database: DatabaseSettings
    auth: AuthSettings
    api: ApiSettings
    calc: CalcSettings = Field(default_factory=CalcSettings)
    object_scope: ObjectScopeSettings = Field(default_factory=ObjectScopeSettings)
    doc_profile: DocProfileSettings = Field(default_factory=DocProfileSettings)
    doc_summary: DocSummarySettings = Field(default_factory=DocSummarySettings)
    doc_sections: DocSectionsSettings = Field(default_factory=DocSectionsSettings)
    faq: FaqSettings = Field(default_factory=FaqSettings)
    kb: KbSettings = Field(default_factory=KbSettings)
    doc_catalog: DocCatalogSettings = Field(default_factory=DocCatalogSettings)
    query_synonyms: list[QuerySynonym] = Field(default_factory=list)
    limit_clarify: LimitClarifySettings = Field(default_factory=LimitClarifySettings)
    doc_scopes: DocScopesSettings = Field(default_factory=DocScopesSettings)
    registry: RegistrySettings = Field(default_factory=RegistrySettings)
    intent_model: IntentModelSettings

    def llm_model(self, role: LlmRole) -> str:
        """Model chat (vai trò LLM duy nhất còn lại)."""
        return self.models.llm_chat

    def llm_url(self, role: LlmRole) -> str:
        """URL Ollama (vai trò LLM duy nhất còn lại)."""
        return self.services.ollama_url


@dataclass
class Chunk:
    """Một đơn vị index: section cha (ngữ cảnh) hoặc đoạn con (được nhúng + tìm)."""

    chunk_id: str  # sha256[:16] của (file + section + text)
    parent_id: str | None  # None với chunk cha
    is_parent: bool
    kind: str  # "section" | "paragraph" | "table" | "formula"
    text: str  # nội dung (chunk cha có tiền tố heading)
    section_path: str  # vd. "3 Các phép kiểm định > 3.1 Phép đo"
    file_stem: str  # stem của file .md nguồn (= tên docx)
