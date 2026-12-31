from langgraph.graph import END, START, StateGraph

from nodes.approval import execute_approved, reject_change, request_approval, route_approval
from nodes.memory import load_preference
from nodes.specialists import report_a, report_b
from nodes.supervisor import summarize
from state_v3 import MissionContext, MissionState


def build_graph(checkpointer, store):
    graph = StateGraph(MissionState, context_schema=MissionContext)

    # 1. 할 일(노드)을 등록한다
    graph.add_node("load_preference", load_preference)
    graph.add_node("report_a", report_a)
    graph.add_node("report_b", report_b)
    graph.add_node("summarize", summarize)
    graph.add_node("request_approval", request_approval)
    graph.add_node("execute_approved", execute_approved)
    graph.add_node("reject_change", reject_change)

    # 2. 순서(엣지)를 잇는다
    graph.add_edge(START, "load_preference")
    graph.add_edge("load_preference", "report_a")
    graph.add_edge("report_a", "report_b")
    graph.add_edge("report_b", "summarize")
    graph.add_edge("summarize", "request_approval")

    # 3. 승인 결과에 따라 갈라진다
    graph.add_conditional_edges("request_approval", route_approval, {
        "approve": "execute_approved",
        "reject": "reject_change",
        "again": "request_approval",
    })
    graph.add_edge("execute_approved", END)
    graph.add_edge("reject_change", END)

    # 4. 체크포인터와 Store를 연결해 완성한다
    return graph.compile(checkpointer=checkpointer, store=store)
