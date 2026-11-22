from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv

load_dotenv()

model = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")


prompt = PromptTemplate(
    template="""
    You are a helpful assistant.
    Answer only from the given API documentation context.
    Cite the filename and page number from the context for each answer.
    Only cite chunks that support your answer.
    If the context is insufficient, just say I don't know.
    context: {context},
    question: {question}.
""",
    input_variables=["context", "question"],
)
