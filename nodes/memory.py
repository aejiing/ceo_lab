from uuid import uuid4

from langgraph.runtime import Runtime

from domain import current_snapshot
from state_v3 import MissionContext, MissionState


def load_preference(state: MissionState, runtime: Runtime[MissionContext]):
    # 1. 이 사용자의 서랍을 정한다
    namespace = ("v3_preferences", state["user_id"])
    preference = state.get("preferred", "")

    if preference:
        # 2. 새 선호를 입력했으면 서랍에 넣는다
        runtime.store.put(namespace, "profile", {"preference": preference})
    else:
        # 3. 입력하지 않았으면 서랍에서 꺼내 본다
        saved = runtime.store.get(namespace, "profile")
        if saved:
            preference = saved.value["preference"]

    # 4. 선호와 새 미션 정보를 돌려준다
    return {
        "preference": preference,
        "operation_id": str(uuid4()),
        "baseline": current_snapshot(),
        "decision": "",
        "result": "",
    }
