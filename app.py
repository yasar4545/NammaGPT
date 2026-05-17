import chainlit as cl
from ollama import AsyncClient

@cl.on_chat_start
async def start_chat():
    cl.user_session.set("interaction", [
        {"role": "system", "content": "You are a helpful assistant."}
    ])
    await cl.Message(content="Hello! NammaGPT is 100% ready. Ask me anything!").send()

@cl.on_message
async def main(message: cl.Message):
    interaction = cl.user_session.get("interaction")
    interaction.append({"role": "user", "content": message.content})
    
    # Empty message created for streaming
    msg = cl.Message(content="")
    await msg.send()
    
    try:
        client = AsyncClient(host='http://127.0.0.1:11434')
        
        # Stream=True enables word-by-word output
        stream = await client.chat(
            model="deepseek-r1:1.5b",
            messages=interaction,
            stream=True
        )
        
        final_answer = ""
        # Loop to print each word as soon as it's generated
        async for chunk in stream:
            token = chunk['message']['content']
            final_answer += token
            await msg.stream_token(token)
            
        await msg.update()
        
        # Save memory
        interaction.append({"role": "assistant", "content": final_answer})
        cl.user_session.set("interaction", interaction)
        
    except Exception as e:
        await cl.Message(content=f"Network Error: {str(e)}").send()