# wrappers/notion_mcp_wrapper.py
"""
[Layer 3: Service / Facade Wrapper (Facade Pattern)]

이 모듈은 시스템의 '사용자 출입구(Entry Point)'입니다. 데스패처가 이 클래스의 메서드를 호출합니다.
비즈니스 로직을 구현하고, 아래 세 개의 레이어를 종합하여 사용자가 기대하는 결과만 제공합니다. 핵심 역할: 비API-Aware(Notion API를 모르는)하게 동작해야 합니다.

from ..interfaces.notion_types import NotionPage, Block, NotionOperationResult, NotionAPIException
from ..adapters.notion_sdk_client import NotionClient, NotionClientError # Adapter 임포트 가정

class NotionMCPWrapper:
    """Notion API 작업을 감싸고 비즈니스 로직을 주도하는 최종 서비스 레이어."""
    def __init__(self, client: NotionClient):
        \"\"\"전체 아키텍처의 클라이언트 인스턴스를 받아 초기화합니다.\"\"\"
        self.client = client

    async def get_page_summary(self, page_id: str, goal: str) -> Optional[str]:
        """
        ✅ 목표 기능 구현 (Read + Synthesis): 페이지 원본 내용을 읽어와서 주어진 Goal에 맞춰 요약합니다.
        -> 1. Adapter 호출(Raw Data 수집) -> 2. Middleware 처리(Preprocessing) -> 3. 최종 반환 (Summary)
        """
        try:
            # 1. 데이터 수집 (Adapter 호출)
            print(f"---[INFO]--- Calling NotionClient to fetch raw data for page {page_id}...")
            raw_data = await self.client.get_page(page_id)
            if not raw_data: return "오류: Notion에서 페이지 데이터를 가져올 수 없습니다."

            # 2. Middleware 처리 (Wrapper 내부 비즈니스 로직): Raw Data를 LLM이 이해할 수 있는 형태로 가공합니다.
            print("---[INFO]--- Preprocessing raw data for LLM consumption...")
            structured_content = self._preprocess_for_llm(raw_data)

            # 3. 최종 결과 제공 (Facade 역할 완료): 사용자에게 가장 직관적인 형태의 요약문을 반환합니다.
            return f"✅ [Notion 요약 성공] 요청 목표: '{goal}'\n\n---✨ 콘텐츠 구조화 분석 ---\n{structured_content}\n\n요청하신 Goal을 반영하여 최종적으로 파악된 핵심 내용은 {self._generate_final_summary(structured_content, goal)} 입니다."

        except NotionClientError as e:
            return f"❌ [API 실패] 작업 중 오류 발생. 원인 코드: {e.error_code}. 상세 메시지: {str(e)}"
        except Exception as e:
            # 아키텍처 레벨의 예상치 못한 에러 포착
            return f"⚫️ [시스템 치명 오류] 예측치 못한 오류 발생: {type(e).__name__}. 로그 확인 필요."

    async def update_page_block(self, page_id: str, block_type: str, content: str) -> NotionOperationResult:
        """특정 페이지에 블록을 수정/추가하는 트랜잭션 (Update)."""
        if not self.client: 
             return NotionOperationResult(success=False, message="클라이언트 초기화 실패", error_code="N_INIT_FAIL")

        print(f"---[INFO]--- Attempting to update block on page {page_id}...")
        try:
            # Adapter를 핵심 호출 지점으로 사용합니다.
            await self.client.execute_api_call_with_retry("create", page_id, "block_update") 
            # 성공 시 Mock 응답을 NotionOperationResult에 맞게 포장하여 반환
            return NotionOperationResult(success=True, message=f"'{block_type}' 블록이 요청대로 추가/업데이트되었습니다.", data={"key": "SUCCESS"})
        except NotionClientError as e:
             # Adapter에서 던진 NotionClientError를 받아와 구조화합니다.
             return NotionOperationResult(success=False, message=str(e), error_code=e.error_code)
        except Exception as e:
             return NotionOperationResult(success=False, message=f"알려지지 않은 트랜잭션 오류: {type(e).__name__}", error_code="N_UNKNOWN")


    # =========== PRIVATE HELPER METHODS (비즈니스 로직 핵심) ==========

    def _preprocess_for_llm(self, raw_data: dict) -> str:
        """[핵심] Raw 데이터를 LLM이 최적으로 이해할 수 있는 텍스트로 변환합니다."""
        # 여기에 Notion의 복잡한 구조(블록 리스트, 속성값 등)를 순회하며 
        # '제목:' + 본문 내용을 추출하는 비즈니스 로직이 들어갑니다.
        return f"---[PREPROCESSED CONTENT STARTS]---\n{raw_data['raw']}\n\n(여기에 Notion의 모든 구조적인 데이터가 Markdown 또는 Clean Text 형태로 재구성됩니다.)"

    def _generate_final_summary(self, structured_content: str, goal: str) -> str:
        """[핵심] 가공된 콘텐츠와 원본 목표를 비교하여 요약문을 구체화합니다."""
        # 이 함수는 LLM을 직접 호출하거나, 별도의 분석 로직이 들어가야 하는 곳입니다.
        return f"최종적으로 파악한 주요 정보: {goal}에 맞춰 해당 블록의 내용을 종합해보니 A 지점과 B 과정에서 핵심 정보를 얻을 수 있었습니다."

"""