from rag.pipeline import main_chain
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

load_dotenv()

messages = []

while True:
    user_input = input("You: ")
    messages.append(AIMessage(user_input))

    if user_input == 'quit':
        break

    result = main_chain.invoke(user_input)
    messages.append(result)
    
    print(result)
