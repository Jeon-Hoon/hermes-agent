# interfaces/notion_types.py
"""
[Layer 1: Domain Model & Interface]

이 모듈은 Notion API의 변화와 관계없이, 이 에이전트가 기대하는 데이터 구조와 동작 규약을 정의합니다.
데이터를 담는 그릇(Container) 역할만 수행하며, 실제로 데이터를 가져오는 로직은 절대 포함해서는 안 됩니다.

---
[Domain Objects]
---

from pydantic import BaseModel
from typing import List, Optional, TypedDict

class NotionPage(TypedDict):
    """노션 페이지의 핵심 구조를 정의합니다."""
    page_id: str  # 필수 값 (Primary Key)
    title: str
    url: str
    # 실제 블록 컬렉션을 단순화하여 저장하는 필드
    blocks: List[dict]

class Block(TypedDict):
    """단일 노션 블록의 구조."""
    type: str  # 예: 'heading1', 'paragraph', 'to_do'
    content: str
    properties: dict # Notion이 지원하는 속성 필드

class NotionOperationResult(BaseModel):
    """모든 Notion API 작업에서 일관되게 사용될 결과 모델입니다."""
    success: bool
    message: str  # 사용자 친화적인 성공/실패 메시지
    data: Optional[dict] = None # 실제 조회된 데이터나 수행된 객체
    error_code: Optional[str] = None # 내부 에러 코드 (ex: N_AUTH_ERROR)
"""

요약: 이 파일은 모든 모듈에서 가져다 쓸 공용 타입 정의가 있는 곳입니다.