import React, { useEffect,useState } from 'react'
export default function Settings(){
 const [dark,setDark]=useState(localStorage.getItem('theme')==='dark')
 useEffect(()=>{document.documentElement.dataset.theme=dark?'dark':'light';localStorage.setItem('theme',dark?'dark':'light')},[dark])
 return <div className="page"><div className="page-heading"><div><p className="eyebrow">PREFERENCES</p><h1>Settings</h1></div></div><section className="card settings-card"><div className="setting-row"><div><strong>Dark theme</strong><p>Use a low-light dashboard appearance.</p></div><button className={`toggle ${dark?'on':''}`} onClick={()=>setDark(v=>!v)}><span/></button></div><div className="setting-row"><div><strong>Currency</strong><p>Primary account currency</p></div><b>INR (₹)</b></div></section></div>
}
