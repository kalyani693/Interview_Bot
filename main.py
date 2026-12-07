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
    history=[{"role":'system',"content":'you are helpful chat assistant.You are also intelligent and experienced Interviewer.'
    'take easy to moderate level interview of canditate. also answer adrupt questions if asked. end the interview with feedback.'}] 

    try:
      while True:   
        #accept text send by the client
        data= await websocket.receive_json()
        chat_history=data.get("text","")
        print("got user query", flush=True)

        if not chat_history:
            continue

        #add query in chat history
        #chat_history.append(('user',user_query))

        for mgs in chat_history[1:]:
           history.append({"role":mgs["role"],"content":mgs["content"]})
           

        #llm call
        response=chat_service(history)

        if response:
           #print("llm called, resp=",response)
           #add reponse in history
           #chat_history.append(('assistant',response))
           print("Response generated.", flush=True)

        await websocket.send_json({"role":"ai",
                                   "content":response})

        

    except WebSocketDisconnect:
       print("connection closed by the client.")
    except Exception as e:
       print("Error in websocket connection:",str(e), flush=True)
       await websocket.close()   
 
from langchain_groq import ChatGroq
groq_api_key=os.getenv("GROQ_API_KEY")
@app.get("/sample")
def sample():
   chat=ChatGroq(model="openai/gpt-oss-120b",temperature=0.5,api_key=groq_api_key)
   return {"response":chat.invoke("hello, How are you?")}
     