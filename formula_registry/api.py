"""Document-scoped review and approved calculation endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field, StrictBool

from auth import get_current_user, require_admin
from db.models import AppUser
from formula_lab.engine import REGISTRY_UNITS, Invalid

from .analyze import analyze
from .drafts import generate_from_docx
from .store import Conflict, Registry

router = APIRouter(prefix='/api', tags=['formula-review'], dependencies=[Depends(get_current_user)])

# Tạo/sửa nháp là việc của kỹ thuật viên; phê duyệt/từ chối là việc của người duyệt.
# Xem và tính bằng công thức đã duyệt mở cho mọi người dùng đã đăng nhập.


class Request(BaseModel):
    model_config = ConfigDict(extra='forbid')
    revision: int = Field(ge=1, strict=True)


class EditRequest(Request):
    proposal: dict


class DecisionRequest(Request):
    # Giữ để tương thích client cũ; người duyệt ghi vào hồ sơ luôn là tài khoản đã đăng nhập.
    reviewer: str | None = Field(default=None, max_length=200)
    note: str = Field(default='', max_length=4000)
    confirmed: StrictBool = False


class AnalyzeRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    latex: str = Field(max_length=2000)


class CalculationRequest(Request):
    inputs: dict
    confirmations: dict = Field(default_factory=dict)


def _reviewer(user: AppUser) -> str:
    return f'{user.full_name} ({user.username})' if user.full_name else user.username


def call(fn, *args):
    try:
        return fn(*args)
    except KeyError:
        raise HTTPException(404, 'Không tìm thấy bản nháp.') from None
    except Conflict as exc:
        raise HTTPException(409, str(exc)) from exc
    except (Invalid, ValueError) as exc:
        raise HTTPException(422, str(exc)) from exc


@router.get('/documents/{document_id}/formula-drafts')
def drafts(document_id: str):
    return {'drafts': Registry().list(document_id), 'units': sorted(REGISTRY_UNITS)}


@router.post('/documents/{document_id}/formula-drafts/generate')
def generate(document_id: str, _user: AppUser = Depends(require_admin)):
    from ingestion import jobs as ingestion_jobs

    source = ingestion_jobs.get_source_path(document_id)
    if source is None:
        raise HTTPException(404, 'Không tìm thấy tài liệu nguồn.')
    return call(generate_from_docx, source, document_id)


@router.post('/documents/{document_id}/formula-drafts/machine-check')
def machine_check_document(document_id: str, _user: AppUser = Depends(require_admin)):
    """Kiểm máy mọi bản nháp của tài liệu; lưu kết quả, không đổi trạng thái duyệt."""
    passed, total = call(Registry().check_machine, document_id)
    return {'passed': passed, 'total': total}


@router.get('/formula-drafts/{id}')
def detail(id: str):
    return call(Registry().get, id)


@router.put('/formula-drafts/{id}')
def edit(id: str, req: EditRequest, _user: AppUser = Depends(require_admin)):
    return call(Registry().update, id, req.revision, req.proposal)


@router.post('/formula-drafts/{id}/analyze')
def analyze_draft(id: str, req: AnalyzeRequest, _user: AppUser = Depends(require_admin)):
    """Gợi ý biểu thức, biến, ý nghĩa, đơn vị cho công thức (có thể đã sửa) theo phần "trong đó" của tài liệu."""
    registry = Registry()
    record = call(registry.get, id)
    siblings = {
        d['source']['fid']: d['source']['latex']
        for d in registry.list(record['source']['document_id'])
    }
    document = Registry._markdown(record['source']['document_id'])
    return analyze(req.latex, record['source'].get('context', ''), siblings, document=document)


class DismissRequest(Request):
    note: str = Field(default='', max_length=4000)


@router.post('/formula-drafts/{id}/dismiss')
def dismiss(id: str, req: DismissRequest, user: AppUser = Depends(require_admin)):
    """Bỏ qua công thức không cần tính (quản trị)."""
    return call(Registry().dismiss, id, req.revision, _reviewer(user), req.note)


@router.post('/formula-drafts/{id}/approve')
def approve(id: str, req: DecisionRequest, user: AppUser = Depends(require_admin)):
    return call(
        Registry().decide, id, req.revision, 'approve', _reviewer(user), req.note, req.confirmed
    )


@router.post('/formula-drafts/{id}/reject')
def reject(id: str, req: DecisionRequest, user: AppUser = Depends(require_admin)):
    return call(
        Registry().decide, id, req.revision, 'reject', _reviewer(user), req.note, req.confirmed
    )


@router.post('/formula-drafts/{id}/calculate')
def compute(id: str, req: CalculationRequest):
    return call(Registry().compute, id, req.revision, req.inputs, req.confirmations)
