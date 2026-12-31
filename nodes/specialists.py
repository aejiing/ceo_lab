import json

from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langgraph.runtime import Runtime

from domain import SCENARIO
from state_v3 import MissionContext, MissionState
from tools import calculate_budget, get_company_budget


def build_specialists(model, search_tool):
    # 1. 시장 담당 만들기
    market_agent = create_agent(
        model=model,
        tools=[search_tool],
        system_prompt=(
            "당신은 시장 담당입니다. "
            "시장 가이드에서 빠른 검증 방법과 "
            "제출할 정보를 확인하세요."
        ),
    )

    # 2. 재무 담당 만들기
    finance_agent = create_agent(
        model=model,
        tools=[
            get_company_budget,
            calculate_budget,
            search_tool,
        ],
        system_prompt=(
            "당신은 재무 담당입니다. "
            "COMP-001의 가용 예산, 예상 잔액과 "
            "축소안 검토 기준을 확인하세요."
        ),
    )

    # 3. 요청을 받아 보고서를 돌려주는 함수
    def market_report(request):
        message = HumanMessage(content=request)
        result = market_agent.invoke({"messages": [message]})
        return result["messages"][-1].text

    def finance_report(request):
        message = HumanMessage(content=request)
        result = finance_agent.invoke({"messages": [message]})
        return result["messages"][-1].text

    # 4. 함수 두 개를 묶어서 반환
    return market_report, finance_report   # 함수 두 개를 묶어서 반환


def report_a(state: MissionState, runtime: Runtime[MissionContext]):
    request = json.dumps({"요청": state["request"], "상황": SCENARIO["event"],
                          "선호": state.get("preference", "")}, ensure_ascii=False)
    return {"expert_a": runtime.context["experts"][0](request)}


def report_b(state: MissionState, runtime: Runtime[MissionContext]):
    request = json.dumps({"요청": state["request"], "상황": SCENARIO["event"],
                          "선호": state.get("preference", "")}, ensure_ascii=False)
    return {"expert_b": runtime.context["experts"][1](request)}
