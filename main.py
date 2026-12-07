import operator
import os
from typing import Annotated, TypedDict
import psycopg
from dotenv import load_dotenv
from langchain_core.messages import AIMessage, AnyMessage, HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.graph import END, START, StateGraph
from tools.flight_tool import search_flights
from tools.tavily_tool import tavily_search
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is not configured")
llm = ChatGroq(model="llama-3.3-70b-versatile")
class TravelState(TypedDict):
    messages: Annotated[list[AnyMessage], operator.add]
    user_query: str
    flight_results: str
    hotel_results: str
    itinerary: str
    llm_calls: int
def flight_agent(state: TravelState):
    return {"flight_results": search_flights(state["user_query"]), "messages": [AIMessage(content="Flight results fetched")], "llm_calls": state.get("llm_calls", 0) + 1}
def hotel_agent(state: TravelState):
    return {"hotel_results": tavily_search(f"Best hotels for {state['user_query']}"), "messages": [AIMessage(content="Hotel information fetched")], "llm_calls": state.get("llm_calls", 0) + 1}
def itinerary_agent(state: TravelState):
    prompt = f"Create a practical travel itinerary.\nUser query: {state['user_query']}\nFlight results: {state['flight_results']}\nHotel results: {state['hotel_results']}"
    response = llm.invoke([SystemMessage(content="You are an expert travel planner."), HumanMessage(content=prompt)])
    return {"itinerary": response.content, "messages": [response], "llm_calls": state.get("llm_calls", 0) + 1}
def final_agent(state: TravelState):
    prompt = f"Generate a clear final travel response.\nFlights: {state['flight_results']}\nHotels: {state['hotel_results']}\nItinerary: {state['itinerary']}"
    response = llm.invoke([HumanMessage(content=prompt)])
    return {"messages": [response], "llm_calls": state.get("llm_calls", 0) + 1}
graph = StateGraph(TravelState)
for name, fn in [("flight_agent", flight_agent), ("hotel_agent", hotel_agent), ("itinerary_agent", itinerary_agent), ("final_agent", final_agent)]:
    graph.add_node(name, fn)
graph.add_edge(START, "flight_agent")
graph.add_edge("flight_agent", "hotel_agent")
graph.add_edge("hotel_agent", "itinerary_agent")
graph.add_edge("itinerary_agent", "final_agent")
graph.add_edge("final_agent", END)
_conn = psycopg.connect(DATABASE_URL)
checkpointer = PostgresSaver(_conn)
checkpointer.setup()
app = graph.compile(checkpointer=checkpointer)
def run_travel_planner(user_query: str, thread_id: str = "default-user") -> dict:
    result = app.invoke({"messages": [HumanMessage(content=user_query)], "user_query": user_query, "flight_results": "", "hotel_results": "", "itinerary": "", "llm_calls": 0}, config={"configurable": {"thread_id": thread_id}})
    return {"response": result["messages"][-1].content, "itinerary": result.get("itinerary", ""), "flights": result.get("flight_results", ""), "hotels": result.get("hotel_results", ""), "llm_calls": result.get("llm_calls", 0)}
if __name__ == "__main__":
    print(run_travel_planner(input("Enter travel request: "))["response"])
