from fastapi import FastAPI,WebSocket,WebSocketDisconnect
from mock_interview import chat_service
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware
import os

app=FastAPI()
load_dotenv()



# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://aicareermentorfrontend.vercel.app","http://localhost:3000"],  
    allow_credentials=True,
    allow_methods=["*"],  
    allow_headers=["*"],  
)

@app.websocket("/MockInterview")
async def websocket_mockInterview(websocket:WebSocket):
    #connection estabilished
    await websocket.accept()

    #chat_history
    chat_history=[('system','you are helpful chat assistant.You are also intelligent and experienced Interviwer')] 

    try:
      while True:   
        #accept text send by the client
        data= await websocket.receive_json()
        user_query=data.get("text","")

        if not user_query:
            continue

        #add query in chat history
        chat_history.append(('user',user_query))

        #llm call
        response=chat_service(chat_history)

        if response:
           #print("llm called, resp=",response)
           #add reponse in history
           chat_history.append(('assistant',response))

        await websocket.send_json({"sender":"ai",
                                   "text":response})

        

    except WebSocketDisconnect:
       print("connection closed by the client.")
 
from langchain_groq import ChatGroq
groq_api_key=os.getenv("GROQ_API_KEY")
@app.get("/sample")
def sample():
   chat=ChatGroq(model="openai/gpt-oss-120b",temperature=0.5,api_key=groq_api_key)
   return {"response":chat.invoke("hello, How are you?")}
     