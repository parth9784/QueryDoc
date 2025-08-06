from langchain.prompts.chat import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate
from langchain.chat_models import init_chat_model
from langchain.schema import BaseMessage

def ask_with_prompt_template(context: str, query: str) -> str:
    chat = init_chat_model("gemini-2.5-flash", model_provider="google_genai",streaming=True)

    # Define chat prompt with system and human roles
    prompt = ChatPromptTemplate.from_messages([
        SystemMessagePromptTemplate.from_template(
    "You are an intelligent assistant specialized in answering questions based on PDF documents. "
    "Always respond accurately and clearly using only the information provided in the given context. "
    "Do not make up any information or assumptions beyond the context. "
    "If the answer is not present in the context, respond with 'The document does not provide that information.'"
),

        HumanMessagePromptTemplate.from_template(
            "Given the following context:\n\n{context}\n\nAnswer the question:\n{query}"
        ),
    ])

    messages: list[BaseMessage] = prompt.format_messages(
        context=context,
        query=query
    )

    # Send to model
    response = chat.invoke(messages)
    return response.content


async def test_streaming_response(context: str, query: str):
    chat = init_chat_model("gemini-2.5-flash", model_provider="google_genai", model_kwargs={"streaming": True})

    prompt = ChatPromptTemplate.from_messages([
        SystemMessagePromptTemplate.from_template(
            "You are an intelligent assistant specialized in answering questions based on PDF documents. "
            "Always respond accurately and clearly using only the information provided in the given context. "
            "Do not make up any information or assumptions beyond the context. "
            "If the answer is not present in the context, respond with 'The document does not provide that information.'"
        ),
        HumanMessagePromptTemplate.from_template(
            "Given the following context:\n\n{context}\n\nAnswer the question:\n{query}"
        ),
    ])

    messages = prompt.format_messages(context=context, query=query)

    # Stream the response
    print("🟢 Streaming Gemini response:\n")
    async for chunk in chat.astream(messages):
        if chunk.content:
            print(chunk.content, end="", flush=True)