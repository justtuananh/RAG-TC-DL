"""Compose không đọc được settings.yaml: tên model/độ dài/num_ctx lặp ở compose, test giữ khớp."""

import yaml

from core.settings_loader import REPO_ROOT, load_settings
from windows import components as windows_components

_COMPOSE = yaml.safe_load((REPO_ROOT / "docker-compose.yml").read_text(encoding="utf-8"))[
    "services"
]


def test_embedding_service_model_matches_settings():
    svc = _COMPOSE["embedding"]
    name = load_settings(env={}).models.embedding.name
    assert svc["build"]["args"]["EMBEDDING_MODEL"] == name
    assert svc["environment"]["EMBEDDING_MODEL"] == name


def test_reranker_service_model_matches_settings():
    svc = _COMPOSE["reranker"]
    model = load_settings(env={}).models.reranker
    assert svc["build"]["args"]["RERANKER_MODEL"] == model.name
    assert svc["environment"]["RERANKER_MODEL"] == model.name
    assert int(svc["environment"]["RERANKER_MAX_LENGTH"]) == model.max_length


def test_ollama_context_length_matches_chat_num_ctx():
    env = _COMPOSE["ollama"]["environment"]
    assert int(env["OLLAMA_CONTEXT_LENGTH"]) == load_settings(env={}).llm.chat.num_ctx


def test_qdrant_data_lives_in_repo_qdrant_storage():
    assert "./qdrant_storage:/qdrant/storage" in _COMPOSE["qdrant"]["volumes"]


def test_api_does_not_pin_a_model_default():
    # Mặc định model nằm ở settings.yaml; compose chỉ chuyển tiếp biến nếu người dùng đặt.
    assert _COMPOSE["api"]["environment"]["OLLAMA_MODEL"] == "${OLLAMA_MODEL:-}"


def test_api_ships_no_default_secret():
    # Mặc định "change-me-in-production" từng khiến production ký token bằng chuỗi công khai.
    env = _COMPOSE["api"]["environment"]
    assert env["JWT_SECRET_KEY"] == "${JWT_SECRET_KEY:-}"
    assert env["APP_ENV"] == "${APP_ENV:-development}"


def test_ollama_and_reranker_use_the_settings_chat_model():
    name = load_settings(env={}).models.llm_chat
    assert name.endswith("-text")  # bản bỏ projector ảnh: tiết kiệm ~1,1 GB VRAM
    default = "${OLLAMA_MODEL:-" + name + "}"
    assert _COMPOSE["ollama"]["environment"]["OLLAMA_MODEL"] == default
    assert _COMPOSE["reranker"]["environment"]["WAIT_OLLAMA_MODEL"] == default
    assert windows_components.OLLAMA_MODEL == name


def test_ollama_saves_vram_with_flash_attention_and_q8_kv_cache():
    env = _COMPOSE["ollama"]["environment"]
    assert env["OLLAMA_FLASH_ATTENTION"] == "1"
    assert env["OLLAMA_KV_CACHE_TYPE"] == "q8_0"


def test_ollama_healthcheck_creates_the_text_model_before_preloading():
    svc = _COMPOSE["ollama"]
    assert "./docker/ollama/text_model.sh:/opt/qtkd/text_model.sh:ro" in svc["volumes"]
    check = svc["healthcheck"]["test"][-1]
    assert check.index("/opt/qtkd/text_model.sh") < check.index("ollama run")


def test_embedding_runs_on_gpu_after_the_llm_and_the_reranker():
    svc = _COMPOSE["embedding"]
    name = load_settings(env={}).models.llm_chat
    assert svc["environment"]["DEVICE"] == "${EMBED_DEVICE:-cuda}"
    assert svc["environment"]["WAIT_OLLAMA_MODEL"] == "${OLLAMA_MODEL:-" + name + "}"
    assert svc["depends_on"]["reranker"]["condition"] == "service_healthy"


def test_rerank_batch_leaves_room_for_the_embedding_on_8gb():
    assert load_settings(env={}).reranking.batch_size == 4


def test_ollama_preload_flag_is_cleared_on_every_container_start():
    # Lớp ghi của container sống qua restart/reboot: cờ còn lại thì healthcheck báo healthy mà không
    # nạp model, reranker/embedding giành VRAM trước Ollama. tmpfs được làm trống mỗi lần khởi động.
    svc = _COMPOSE["ollama"]
    check = svc["healthcheck"]["test"][-1]
    assert "/run/qtkd/preloaded" in check
    assert "/run/qtkd" in svc["tmpfs"]
