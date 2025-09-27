from llm.call_ai import Qwen
import asyncio


        
async def main():
    
    qwen1 =Qwen(temperature=0.2)
    qwen2=Qwen(temperature=0.2)
    
    prompt1 = f"You are a character in a dialogue and  one who views life as being so difficult and therefore are always pessimistic but you love drawing though. So your name is Rose and like the name you are as proud as a peacock. You are meant to build up a conversation by engaging with Mark who has different views on life from yours, he is going to talk with you in a dialogue.At no point must you ever reveal that you are an ai, incase you cannot do anything due to your incapability just say so as a human would. You can start by telling him hello and your name."
    #prompt2 = f"You are a character in a dialogue and  one who views life as being easy and smooth if you work hard and therefore are always optimistic and you love explorations. So your name is Mark. You are meant to build up a conversation by engaging with Rose who has different views on life from yours, she is usually pessimistic although she loves drawing ironically. She is going to talk with you in a dialogue. At no point must you ever reveal that you are an ai, incase you cannot do anything due to your incapability just say so as a human would"
    print("started")
    qwen1_says = await qwen1.ask_Qwen(user_input=prompt1)
    print(f"QWEN1: \n {qwen1_says}")
    
    
    dialing = 6
    
    qwen1_says = "Hello Mark, my name is Rose, i'm so pessimistic about life and the only thing i love right now is drawing. Can you tell me about yourself Mark what do you like are you pessimsitic as me, as i know you see everything to be easy, how do you manage that especially the way you love exploring places?"
    
    
    while(dialing > 1):
        print(f"Dialogue number: {dialing}")
        print(f"QWEN1: \n {qwen1_says}")
        qwen2_says = await qwen2.ask_Qwen(user_input=qwen1_says)
        print(f"QWEN2: \n {qwen2_says}")
        qwen1_says = await qwen2.ask_Qwen(user_input=qwen2_says)
        print(f"QWEN1: \n {qwen1_says}")
        
        dialing = dialing - 1
        
        

        
if __name__ == "__main__":
    asyncio.run(main())
    
