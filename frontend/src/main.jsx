import React, {useState} from 'react';
import {createRoot} from 'react-dom/client';
import './style.css';

function App(){
  const [query,setQuery]=useState(''); const [result,setResult]=useState(null); const [loading,setLoading]=useState(false); const [error,setError]=useState('');
  async function submit(e){e.preventDefault(); if(!query.trim()) return; setLoading(true); setError(''); setResult(null); try{const r=await fetch('http://localhost:8000/plan-trip',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({query})}); const data=await r.json(); if(!r.ok) throw new Error(data.detail||'Request failed'); setResult(data);}catch(err){setError(err.message)}finally{setLoading(false)}}
  return <main><h1>✈️ AI Travel Planner</h1><p>Build a personalized trip with flights, hotels, and an itinerary.</p><form onSubmit={submit}><textarea value={query} onChange={e=>setQuery(e.target.value)} placeholder="Plan a 7-day Japan trip under 200,000 INR..."/><button disabled={loading}>{loading?'Planning…':'Generate plan'}</button></form>{error&&<div className="error">{error}</div>}{result&&<section><h2>Travel plan</h2><pre>{result.response}</pre><details><summary>Research details</summary><h3>Flights</h3><pre>{result.flights}</pre><h3>Hotels</h3><pre>{result.hotels}</pre><h3>Itinerary</h3><pre>{result.itinerary}</pre></details></section>}</main>}
createRoot(document.getElementById('root')).render(<App/>);
