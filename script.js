function sendMessage(){

let input = document.getElementById("message")
let message = input.value

if(message.trim() === "") return

addUserMessage(message)

input.value=""

fetch("/chat",{
method:"POST",
headers:{
"Content-Type":"application/json"
},
body:JSON.stringify({message:message})
})

.then(res=>res.json())
.then(data=>{
addBotMessage(data.reply)
})

}


function addUserMessage(text){

let chat = document.getElementById("chat-box")

let msg = document.createElement("div")
msg.className="user-message"
msg.innerText=text

chat.appendChild(msg)

chat.scrollTop = chat.scrollHeight
}


function addBotMessage(text){

let chat = document.getElementById("chat-box")

let msg = document.createElement("div")
msg.className="bot-message"
msg.innerText=text

chat.appendChild(msg)

chat.scrollTop = chat.scrollHeight
}


function sendQuick(text){

document.getElementById("message").value=text
sendMessage()

}