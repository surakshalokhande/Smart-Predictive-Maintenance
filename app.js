const liveCanvas=document.querySelector("#dashboard #live"), histCanvas=document.querySelector("#dashboard #hist");
const lc=liveCanvas.getContext("2d"), hc=histCanvas.getContext("2d");
let liveData=[],histData=[],demoMode=null;

function fit(c){let w=c.canvas.clientWidth||500,h=c.canvas.clientHeight||220,d=devicePixelRatio||1;c.canvas.width=w*d;c.canvas.height=h*d;c.setTransform(d,0,0,d,0,0);return[w,h]}
function chart(c,a,fields){let [w,h]=fit(c);c.clearRect(0,0,w,h);if(!a.length)return;
let vals=fields.flatMap(f=>a.map(x=>Number(x[f])||0)),mn=Math.min(...vals),mx=Math.max(...vals);if(mx===mn){mx++;mn--}
c.strokeStyle="#203044";c.lineWidth=1;for(let i=0;i<5;i++){let y=10+i*(h-35)/4;c.beginPath();c.moveTo(35,y);c.lineTo(w-8,y);c.stroke()}
fields.forEach((f,k)=>{c.beginPath();c.lineWidth=2;c.strokeStyle=["#52d6ff","#62e69a","#ffd166"][k];a.forEach((x,i)=>{let X=35+i*(w-43)/Math.max(1,a.length-1),Y=10+(mx-(Number(x[f])||0))/(mx-mn)*(h-35);i?c.lineTo(X,Y):c.moveTo(X,Y)});c.stroke()})}
function render(){chart(lc,liveData,["ax","ay","az"]);chart(hc,histData,["rms"])}

function apply(s){
 document.getElementById("connection").textContent=s.connection||"WAITING";
 document.getElementById("condition").textContent=s.condition||"WAITING";
 document.getElementById("prediction").textContent=s.condition||"WAITING";
 document.getElementById("confidence").textContent="Confidence "+(s.confidence||0)+"%";
 document.getElementById("rms").textContent=s.rms==null?"--":Number(s.rms).toFixed(3);
 ["ax","ay","az"].forEach(k=>document.getElementById(k).textContent=s[k]==null?"--":Number(s[k]).toFixed(3));
 document.getElementById("baseline").textContent=s.calibrated?"LEARNED":"NOT LEARNED";
 document.getElementById("samples").textContent=s.samples||0;
 document.getElementById("alert").textContent=(s.condition==="WARNING"||s.condition==="FAULT")?"ATTENTION":"CLEAR";
 document.getElementById("reason").textContent=s.reason||"No alert";
 document.getElementById("alertText").textContent=s.reason||"No maintenance alert";
 document.getElementById("liveAx").textContent=s.ax==null?"--":Number(s.ax).toFixed(3);
 document.getElementById("liveAy").textContent=s.ay==null?"--":Number(s.ay).toFixed(3);
 document.getElementById("liveAz").textContent=s.az==null?"--":Number(s.az).toFixed(3);
 document.getElementById("liveRms").textContent=s.rms==null?"--":Number(s.rms).toFixed(3);
 document.getElementById("aiCondition").textContent=s.condition||"WAITING";
 document.getElementById("aiConfidence").textContent="Confidence "+(s.confidence||0)+"%";
 document.getElementById("aiReason").textContent=s.reason||"Waiting for sensor data.";
 document.getElementById("historyCount").textContent=s.samples||0;
 let cl=s.condition==="FAULT"?"bad":s.condition==="WARNING"?"warn":"good";
 ["condition","prediction","alert","aiCondition"].forEach(id=>document.getElementById(id).className=cl);
}
async function poll(){
 if(demoMode){apply(demoMode);return}
 try{
  const s=await (await fetch("/api/status",{cache:"no-store"})).json(); apply(s);
  const a=await (await fetch("/api/history?limit=120",{cache:"no-store"})).json();
  liveData=a.slice(-60);histData=a;render();
 }catch(e){document.getElementById("connection").textContent="BACKEND OFFLINE"}
}
async function calibrate(){try{const x=await(await fetch("/api/calibrate",{method:"POST"})).json();alert(x.message);demoMode=null;poll()}catch(e){alert("Backend is not running.")}}
async function resetData(){if(!confirm("Reset readings and AI baseline?"))return;await fetch("/api/reset",{method:"POST"});liveData=[];histData=[];demoMode=null;render();poll()}
function demo(c){demoMode={connection:"DEMO",condition:c,confidence:c==="NORMAL"?97:90,rms:c==="NORMAL"?9.8:c==="WARNING"?13.2:18.5,ax:.2,ay:-.1,az:9.8,calibrated:true,samples:60,reason:"Browser demo mode — click REAL HARDWARE MODE for ESP32 data."}}
function demoModeOff(){demoMode=null;poll()}
document.querySelectorAll(".nav").forEach(btn=>btn.addEventListener("click",()=>{
 document.querySelectorAll(".nav").forEach(x=>x.classList.remove("active"));btn.classList.add("active");
 document.querySelectorAll(".page").forEach(x=>x.classList.remove("activePage"));
 const id=btn.dataset.page;document.getElementById(id).classList.add("activePage");
 document.getElementById("pageTitle").textContent=btn.textContent.toUpperCase();
 if(id==="dashboard")setTimeout(render,20);
}));
setInterval(()=>document.getElementById("clock").textContent=new Date().toLocaleString(),1000);
setInterval(poll,1000);poll();window.addEventListener("resize",render);
