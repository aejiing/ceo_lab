import json

from langgraph.runtime import Runtime

from domain import SCENARIO, choose_option
from state_v3 import MissionContext, MissionState


def summarize(state: MissionState, runtime: Runtime[MissionContext]):
    # 1. 재료 다섯 가지를 문자열 하나로 묶는다
    request = json.dumps({
        "보고서 A": state["expert_a"],
        "보고서 B": state["expert_b"],
        "상황": SCENARIO["event"],
        "선호": state.get("preference", ""),
        "선택지": SCENARIO["options"],
    }, ensure_ascii=False)

    # 2. 팀장에게 넘기고 답을 받는다
    answer = runtime.context["supervisor"](request)

    # 3. 허용 목록에 없는 옵션이면 추천 옵션으로 바꾼다
    option_id = answer["option_id"]
    if choose_option(option_id) is None:
        option_id = SCENARIO["recommended"]

    # 4. 제안 글과 옵션을 돌려준다
    return {"proposal": answer["summary"], "option_id": option_id}
