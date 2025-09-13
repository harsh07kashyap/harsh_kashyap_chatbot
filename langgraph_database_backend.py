from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage,HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph.message import add_messages
from dotenv import load_dotenv
import os
import sqlite3

load_dotenv()
# google_api_key = str(os.getenv("GOOGLE_API_KEY"))
print("GOOGLE_API_KEY loaded:", os.getenv("GOOGLE_API_KEY") is not None)
llm=ChatGoogleGenerativeAI(model='gemini-1.5-flash',google_api_key="AIzaSyBOUVnsI51P86VuV7re58DneDNKfTUAeLk")

class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

def chat_node(state: ChatState):
    messages = state['messages']
    response = llm.invoke(messages)
    return {"messages": [response]}

conn=sqlite3.connect(database="chatbot.db",check_same_thread=False)

# Checkpointer
checkpointer = SqliteSaver(conn=conn)

graph = StateGraph(ChatState)
graph.add_node("chat_node", chat_node)
graph.add_edge(START, "chat_node")
graph.add_edge("chat_node", END)

# for message_chunk,metadata in chatbot.stream(
#     {'messages': [HumanMessage(content='What is the receipe to make pasta')]},
#     config={'configurable': {'thread_id': 'thread-1'}},
#     stream_mode='messages'
# ):
#     if message_chunk.content:
#         print(message_chunk.content,end="",flush=True)

chatbot = graph.compile(checkpointer=checkpointer)

def retrieve_all_threads():
    all_threads = set()
    for checkpoint in checkpointer.list(None):
        all_threads.add(checkpoint.config['configurable']['thread_id'])

    return list(all_threads)

# CONFIG={'configurable': {'thread_id': 'thread-1'}}

# response=chatbot.invoke({'messages': [HumanMessage(content='My name is Harsh')]},config=CONFIG)
# print(response)