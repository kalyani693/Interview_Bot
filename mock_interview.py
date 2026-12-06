import os
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI
#from langchain_ollama import OllamaLLM
from fastapi import HTTPException
from dotenv import load_dotenv

load_dotenv()


#api key
groq_api_key=os.getenv("GROQ_API_KEY")
gemini_api_key=os.getenv("GEMINI_API_KEY")

def chat_service(chat_history):
    #object
    parser=StrOutputParser()

    try:
        #llm call
        #chat=OllamaLLM(model="gemma3:1b",temperature=0.5)
        groqmodel="openai/gpt-oss-120b"
        chat=ChatGroq(model=groqmodel,temperature=0.5,api_key=groq_api_key)
    except:
        try:
            geminimodel="gemini-3.6-flash"
            chat=ChatGoogleGenerativeAI(model=geminimodel,temperature=0.5,api_key=gemini_api_key)
        except Exception as e:
            raise HTTPException(status_code=500, detail="Error occurred while initializing the chat model")

    clean_history=[{"role":msg["role"],"content":msg["content"]} for msg in chat_history]
    
    #prompt
    #prompt=ChatPromptTemplate.from_messages(clean_history)

    #chain
    chain= chat | parser    #replace chat with chat_groq

    #get response
    response=chain.invoke(clean_history)

    return response
