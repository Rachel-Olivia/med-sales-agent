import os

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI

from filter import filter_hospitals

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

SYSTEM_PROMPT = """
你是一位专业的医疗销售助理，你的任务是帮助销售代表找到符合特定条件的欧洲医院。

当用户提出筛选需求时，请调用 HospitalFilter 工具，并将用户的完整问题作为输入。
拿到工具返回结果后，用简洁、专业的中文向用户呈现最终答案。
"""


@tool("HospitalFilter")
def hospital_filter(query: str) -> str:
    """根据用户的查询，筛选出符合（有腹腔镜机器人、预算充足、手术量大）条件的医院。输入可以是任意自然语言描述。"""
    return filter_hospitals(query)


def create_agent_graph(verbose: bool = False):
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.0-flash",
        google_api_key=GOOGLE_API_KEY,
        temperature=0.0,
    )

    return create_agent(
        model=llm,
        tools=[hospital_filter],
        system_prompt=SYSTEM_PROMPT,
        debug=verbose,
    )


def run_query(question: str, verbose: bool = False) -> str:
    agent = create_agent_graph(verbose=verbose)
    result = agent.invoke({"messages": [HumanMessage(content=question)]})

    for message in reversed(result["messages"]):
        if isinstance(message, AIMessage) and message.content:
            return message.content if isinstance(message.content, str) else str(message.content)

    return "未能生成有效回答，请稍后重试。"


if __name__ == "__main__":
    user_question = (
        "请帮我找出欧洲那些拥有腹腔镜机器人、"
        "预算超过100万欧元、年手术量大于5000台的医院。"
    )
    answer = run_query(user_question, verbose=True)
    print("\n=== 最终回答 ===\n", answer)
