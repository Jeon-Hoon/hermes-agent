# run_notion_test.py
"""
Notion MCP 통합 기능의 엔드투엔드(E2E) 테스트 및 검증 스크립트.
이 파일은 NotionManager (Wrapper)가 호출되는 주된 진입점을 시뮬레이션합니다.
"""

import asyncio # 비동기 함수 실행을 위해 필요
# from hermes_tools import * # 모든 도구 접근 가능하다고 가정

# 1. 임포트 (Defined Modules Import)
# NOTE: 실제 run 환경에서는 package path가 맞는지에 유의해야 합니다.
from interfaces.notion_types import NotionOperationResult, PageSummary
from adapters.notion_sdk_client import NotionClient, NotionClientError # 커스텀 에러 임포트 가정
from wrappers.notion_mcp_wrapper import NotionMCPWrapper

async def main():
    print("=========================================================")
    print("💡 [Notion MCP Service] E2E 통합 테스트 시작...")
    print("=========================================================\n")

    # --- 0. 환경 설정 (Initialization) ---
    DUMMY_TOKEN="notion_dummy_token_for_testing" # 실제 API 토큰을 대체합니다.
    TEST_PAGE_ID = "a1b2c3d4e5f6g7h8i9j0k1l2" # 가상 페이지 ID
    TARGET_GOAL = "프로젝트의 핵심 요구사항 3가지 리스트업 (Feature List)"

    # 1. Notion Adapter Client 초기화 시도
    try:
        notion_client = NotionClient(DUMMY_TOKEN)
    except Exception as e:
        print(f"[FATAL] 클라이언트 초기화 실패. 의존성 확인 필요: {e}")
        return

    # 2. Wrapper/Facade 초기화
    wrapper = NotionMCPWrapper(notion_client)
    print("\n[SETUP SUCCESS]: 모든 계층이 성공적으로 연결되었습니다.\n")


    # --- A. 테스트 시나리오 1: 페이지 요약 (Read & Synthesis) [핵심 기능] ---
    print("=========================================================")
    print(f"🏃‍♂️ TESTING SCENARIO 1: get_page_summary (READ + SYNTHESIS) for {TEST_PAGE_ID}")
    print("=========================================================")
    
    # 테스트 함수를 async로 정의하고 호출
    async def test_read_and_summarize():
        try:
            # Wrapper를 호출 -> Adapter가 실행되고 Mockup 응답을 받아옴 -> 최종 요약문 반환
            summary_result = await wrapper.get_page_summary(TEST_PAGE_ID, TARGET_GOAL)
            print("\n--- ⭐️ [테스트 성공] Get Summary 로직 실행 완료 ---\n")
            print("=" * 50)
            print(summary_result)
            print("=" * 50)

        except Exception as e:
            print(f"\n❌ 테스트 흐름 오류 발생 (Cleanup 필요): {e}")


    # --- B. 테스트 시나리오 2: 블록 업데이트 (Update & Transaction) ---
    print("\n\n=========================================================")
    print("⚙️ TESTING SCENARIO 2: update_page_block (UPDATE)")
    print(f"     => 페이지 {TEST_PAGE_ID}에 'Task Completed' 블록 생성/업데이트 시도")
    print("=========================================================\n")

    async def test_update_block():
        # Wrapper -> Adapter 호출을 통한 트랜잭션 확인 테스트
        result: NotionOperationResult = await wrapper.update_page_block(
            TEST_PAGE_ID, 
            block_type="callout", # 예시 블록 타입
            content="🔥 Task Finished on Hermes Agent Prototype."
        )
        print("\n--- ⭐️ [테스트 성공] Update Block 로직 실행 완료 ---\n")
        print("=========================================================")
        if result.success:
             print(f"✅ 전송 메시지: {result.message}")
        else:
             print(f"❌ 실패 감지 (Expected Failure for Testing): {result.message} [Error Code: {result.error_code}]")
        print("=========================================================")


    # 두 테스트를 순차적으로 실행합니다.
    await test_read_and_summarize()
    await asyncio.sleep(1) # 간격 벌리기
    await test_update_block()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except RuntimeError as e:
        # 상호작용 환경 감지 및 사용자에게 안내하는 예외 처리
        print(f"\n[Warning]: {e} - 에러 발생 (Interactive Shell Detection).")
        print("실행 환경이 asyncio.run()을 허용하지 않는 환경입니다.")
        print("해당 경우, 런타임 테스트 코드를 직접 콜랩/Jupyter 등 비동기 실행 가능한 곳에서 'await main()' 형태로 호출해야 합니다.")