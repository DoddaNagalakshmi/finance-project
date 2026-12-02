import React, { useState } from 'react'
import { Send, Bot, User } from 'lucide-react'
import { api } from '../services/api'
export default function Chatbot(){
 const [messages,setMessages]=useState([{role:'assistant',text:'Hello! I can analyze your actual financial records. What would you like to know?'}]),[text,setText]=useState(''),[busy,setBusy]=useState(false)
 const send=async e=>{e.preventDefault();if(!text.trim())return;const question=text.trim();setMessages(m=>[...m,{role:'user',text:question}]);setText('');setBusy(true);try{const d=await api.post('/api/ai/chat',{message:question});setMessages(m=>[...m,{role:'assistant',text:d.response}])}catch(err){setMessages(m=>[...m,{role:'assistant',text:err.message}])}finally{setBusy(false)}}
 return <div className="page"><div className="page-heading"><div><p className="eyebrow">PERSONAL ASSISTANT</p><h1>AI Finance Assistant</h1></div></div>
 <section className="chat-card"><div className="privacy-note">Questions about your recorded finances are answered locally. General questions may be sent to OpenAI; your transactions and account data are never included.</div><div className="chat-messages">{messages.map((m,i)=><div className={`chat-message ${m.role}`} key={i}>{m.role==='assistant'?<span className="chat-avatar bot"><Bot size={18}/></span>:<span className="chat-avatar user"><User size={18}/></span>}<div>{m.text}</div></div>)}</div>
 <form className="chat-input" onSubmit={send}><input value={text} onChange={e=>setText(e.target.value)} placeholder="Ask about your income, spending or budget..." disabled={busy}/><button disabled={busy}><Send size={18}/></button></form></section></div>
}
