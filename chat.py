import ollama
print("\n Chatbot")
while True:
    user_input=input("\n You:")
    
    if user_input=="exit":
        print("\n Exiting the chatbot. Goodbye!")
        break
    response=ollama.chat(model="llama3.2",messages=[{"role":"user","content":user_input}])
    print("\n Chatbot:",response["message"]["content"])