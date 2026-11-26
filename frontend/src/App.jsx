import { useState } from "react";
const sample = `Artificial Intelligence is transforming the education industry by making learning more personalized, interactive, and accessible. AI-powered tools help students understand complex topics, generate study materials, summarize lengthy documents, and receive instant feedback. Teachers can use AI to automate administrative tasks, evaluate student performance, and identify areas where individual students need additional support. Technologies such as machine learning, natural language processing, and generative AI are enabling intelligent tutoring systems that adapt to each student's learning pace. However, educational institutions must also address challenges such as data privacy, accuracy, and overdependence on AI tools. When used responsibly, artificial intelligence can improve teaching efficiency, enhance student engagement, and create better learning experiences.`;

export default function App(){
 const [text,setText]=useState(""),[email,setEmail]=useState(""),[sendEmail,setSendEmail]=useState(true);
 const [loading,setLoading]=useState(false),[result,setResult]=useState(null),[error,setError]=useState(""),[copied,setCopied]=useState(false);
 async function submit(e){
  e.preventDefault();setError("");setResult(null);
  if(text.trim().length<50){setError("Please enter at least 50 characters.");return;}
  if(sendEmail && email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)){setError("Enter a valid email address.");return;}
  setLoading(true);
  try{
   const r=await fetch("/api/v1/summarize",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({text,recipient_email:sendEmail&&email?email:null,send_email:sendEmail})});
   const d=await r.json();if(!r.ok)throw new Error(d.detail||"Request failed.");setResult(d);
  }catch(err){setError(err.message||"Could not reach the backend. Check that the services are running.");}
  finally{setLoading(false);}
 }
 async function copy(){await navigator.clipboard.writeText(result.summary.summary_text);setCopied(true);}
 return <main className="shell">
  <nav><a className="brand" href="#"><b>b.</b> briefly</a><span className="local"><i/> LOCAL AI WORKSPACE</span></nav>
  <header><small>YOUR PERSONAL AI READING ASSISTANT</small><h1>Less reading.<br/><em>More understanding.</em></h1><p>Turn lengthy text into clear takeaways, then send the essentials straight to your inbox.</p></header>
  <section className="workspace">
   <form className="panel" onSubmit={submit}>
    <div className="heading"><h2><i>01</i> Your source text</h2><button type="button" className="link" onClick={()=>{setText(sample);setResult(null);}}>Load sample ↗</button></div>
    <textarea value={text} onChange={e=>setText(e.target.value)} maxLength={20000} placeholder="Paste an article, meeting notes, research, or any long text here..."/>
    <div className="counter"><span>Minimum 50 · Maximum 20,000 characters</span><span>{text.length.toLocaleString()} / 20,000</span></div>
    <div className="emailbox"><h2><i>02</i> Deliver to inbox</h2><label>Email address<input type="email" value={email} onChange={e=>setEmail(e.target.value)} placeholder="you@example.com"/></label>
     <label className="toggle"><input type="checkbox" checked={sendEmail} onChange={e=>setSendEmail(e.target.checked)}/><span/><b>Send summary automatically<small>{sendEmail?"n8n webhook email delivery enabled":"Email delivery turned off"}</small></b></label>
    </div>
    {error&&<div className="error">{error}</div>}
    <button className="primary" disabled={loading||text.trim().length<50}>{loading?"Generating your summary...":"Generate summary"} <b>→</b></button>
    <p className="privacy">Runs on your local Ollama model. Your text is sent to the services you run.</p>
   </form>
   <aside className="panel output">
    <div className="heading"><h2><i>03</i> Summary preview</h2>{result&&<button className="link" onClick={copy}>{copied?"Copied ✓":"Copy summary ↗"}</button>}</div>
    {!result&&!loading&&<div className="empty"><div>✳</div><h3>Your clarity starts here.</h3><p>Your structured summary will appear here with one headline and three key takeaways.</p><hr/><hr/><hr/></div>}
    {loading&&<div className="empty"><div className="spinner"/><h3>Reading between the lines...</h3><p>The AI service is retrieving context and asking the language model to summarize.</p></div>}
    {result&&<div className="summary"><small>GENERATED HEADLINE</small><h3>{result.summary.headline}</h3><small>KEY TAKEAWAYS</small><ol>{result.summary.bullets.map((b,i)=><li key={i}><b>0{i+1}</b>{b}</li>)}</ol><div className="rag"><b>RAG context:</b> {result.summary.retrieved_terms.join(", ")||"No glossary terms matched"}</div><div className={"status "+result.email_status}><b>Email status: {result.email_status.replaceAll("_"," ")}</b><p>{result.email_detail}</p></div></div>}
    <div className="foot">POWERED BY OLLAMA · LLAMA 3.2 <span>BRIEFLY / AI</span></div>
   </aside>
  </section>
  <section className="under"><small>UNDER THE HOOD</small><h2>One request. A thoughtful pipeline.</h2><div className="steps">{[["01","Validate","FastAPI + Pydantic checks your input."],["02","Retrieve","Glossary lookup adds relevant definitions."],["03","Generate","Agent tool calls Ollama with a few-shot prompt."],["04","Deliver","n8n webhook triggers your email workflow."]].map(x=><article key={x[0]}><b>{x[0]}</b><strong>{x[1]}</strong><p>{x[2]}</p></article>)}</div></section>
  <footer>BRIEFLY · TEXT SUMMARIZATION MICROSERVICE <span>Built for learning, designed for clarity.</span></footer>
 </main>
}
