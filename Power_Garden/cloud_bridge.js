// Streamlit's documented component protocol carries results from the Python model.
(()=>{
  const originalFetch=window.fetch.bind(window),queue=[],pending=new Map();
  const nonce=Date.now().toString(36)+'-'+Math.random().toString(36).slice(2,7);
  let sequence=0,ready=false,inFlight=null;
  const send=(type,fields={})=>window.parent.postMessage({isStreamlitMessage:true,type,...fields},'*');
  function fitFrame(){let height=800;try{height=window.parent.innerHeight-105}catch{}height=Math.max(560,Math.min(1000,height));send('streamlit:setFrameHeight',{height})}
  function pump(){if(!ready||inFlight||!queue.length)return;const jobs=queue.splice(0,100);inFlight={id:nonce+'-packet-'+(++sequence),jobs};send('streamlit:setComponentValue',{value:inFlight,dataType:'json'})}
  window.addEventListener('message',event=>{
    if(event.source!==window.parent||event.data?.type!=='streamlit:render')return;
    ready=true;const response=event.data.args?.response;
    if(response&&inFlight&&response.id===inFlight.id){
      const results=new Map((response.results||[]).map(row=>[row.id,row]));
      for(const job of inFlight.jobs){const waiter=pending.get(job.id);if(!waiter)continue;clearTimeout(waiter.timer);pending.delete(job.id);const row=results.get(job.id);if(!row)waiter.reject(Error(response.error||'The Python calculation did not return a result.'));else waiter.resolve(new Response(JSON.stringify(row.body),{status:row.status,headers:{'Content-Type':'application/json'}}))}
      inFlight=null;
    }
    queueMicrotask(pump);
  });
  window.fetch=(url,options={})=>{
    if(url!=='/solve')return originalFetch(url,options);
    return new Promise((resolve,reject)=>{
      const id=nonce+'-job-'+(++sequence);let inputs;
      try{inputs=JSON.parse(options.body||'{}')}catch{reject(Error('Invalid solver request.'));return}
      const timer=setTimeout(()=>{pending.delete(id);reject(Error('The Python session did not respond. Reload the hosted game and try again.'))},90000);
      pending.set(id,{resolve,reject,timer});queue.push({id,inputs});queueMicrotask(pump);
    });
  };
  window.powerGardenSolveMany=points=>Promise.all(points.map(async inputs=>{const response=await window.fetch('/solve',{method:'POST',body:JSON.stringify(inputs)});return {ok:response.ok,data:await response.json()}}));
  function start(){send('streamlit:componentReady',{apiVersion:1});fitFrame()}
  window.addEventListener('resize',fitFrame);
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
})();
