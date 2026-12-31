from langgraph.types import interrupt

from domain import SCENARIO, apply_approved, choose_option
from state_v3 import MissionState


def request_approval(state: MissionState):
    # 1. 보여 줄 내용을 만든다
    options = "\n".join(
        f"- {option['id']}: {option['label']}"
        for option in SCENARIO["options"]
    )
    message = (
        f"[제안]\n{state['proposal']}\n\n"
        f"[선택지]\n{options}\n\n"
        f"[현재 선택] {state['option_id']}"
    )

    # 2. 여기서 멈추고 사용자의 답을 기다린다
    response = interrupt(message)

    # 3. 승인이나 거절이면 그대로 넘긴다
    if response["decision"] != "edit":
        return {"decision": response["decision"]}

    # 4. 수정이면 옵션을 검사하고 다시 승인을 받는다
    option_id = response.get("option_id")
    if choose_option(option_id) is None:
        option_id = state["option_id"]
    return {"decision": "again", "option_id": option_id}


def route_approval(state: MissionState):
    return state["decision"]


def execute_approved(state: MissionState):
    option = choose_option(state["option_id"])
    result = apply_approved(option, state["operation_id"], state["baseline"])
    return {"result": result}


def reject_change(state: MissionState):
    return {"result": "거절했습니다. 업무 데이터는 변경하지 않았습니다."}
