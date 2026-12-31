"use strict";
const $ = id => document.getElementById(id);
const tabs = [...document.querySelectorAll("nav button")];
const months = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(" ");
const weekdays = "Mon Tue Wed Thu Fri Sat Sun".split(" ");
const colors = ["#2dd4bf","#60a5fa","#f59e0b","#8493a8"];
const fmt = n => n == null ? "—" : n.toLocaleString("en-US");
const pct = n => n == null ? "—" : n.toFixed(2)+"%";
const ratio = (a,b) => b ? 100*a/b : null;
const arrival = r => ratio(r[2],r[1]);
const departure = r => ratio(r[5],r[4]);
const major = r => ratio(r[3],r[1]);
const mean = r => r[8] ? (r[7]/60/r[8]).toFixed(2)+" min" : "—";
const shade = (n,v,min) => n<min ? 3 : v<2 ? 0 : v<4 ? 1 : 2;
const label = s => s || "(Missing)";
const unique = a => [...new Set(a)].sort();
const cache = {};
let page, data, version=0;

function options(id,values,keys=values) {
  $(id).replaceChildren(new Option("All",""),...values.map((v,i)=>new Option(v,keys[i])));
}
options("month",months,months.map((_,i)=>i+1));
function directions(){
  options("direction",unique(data.pairs.filter(([r])=>matches("relation",label(r))).map(p=>label(p[1]))));
}
async function openPage(i){
  const token=++version;
  page=i;
  tabs.forEach((t,j)=>t.setAttribute("aria-current",i===j));
  $("status").textContent="Loading report…";
  $("cards").replaceChildren();
  $("plots").replaceChildren();
  document.querySelectorAll("form button,form select").forEach(e=>e.disabled=true);
  try{
    const name=["overview","operations","network"][i];
    if(!cache[name]){
      const res=await fetch("assets/data/"+name+".json");
      if(!res.ok) throw Error(res.status);
      cache[name]=await res.json();
    }
    if(token!==version)return;
    data=cache[name];
    for(const [id,show] of Object.entries({relation:i>0,direction:i===1,point:i===2}))
      $(id).parentElement.hidden=!show;
    if(i)options("relation",unique(data.pairs.map(p=>label(p[0]))));
    if(i===1)directions();
    if(i===2)options("point",data.points.map(p=>p[0]));
    document.querySelectorAll("form button,form select").forEach(e=>e.disabled=false);
    render();
  }catch(e){
    if(token===version)$("status").textContent="Report unavailable. Retry the tab over HTTP.";
    console.error(e);
  }
}
tabs.forEach((t,i)=>t.onclick=()=>openPage(i));
document.querySelector("form").onchange=e=>{
  if(page===1 && e.target.id==="relation")directions();
  render();
};
$("reset").onclick=()=>{$("month").value="";openPage(page)};
const matches=(id,x)=>!$(id).value || $(id).value===String(x);
const month=date=>Number(date.slice(5,7));
function combine(rows,key,start){
  const groups=new Map();
  for(const row of rows){
    const k=key(row);
    if(!groups.has(k))groups.set(k,row.slice(start));
    else row.slice(start).forEach((v,i)=>{
      if(v!=null)groups.get(k)[i]+=v;
    });
  }
  return groups;
}
const total=rows=>combine(rows,()=>0,0).get(0);
function card(title,value,note=""){
  const el=document.createElement("article");
  el.innerHTML=title+"<strong>"+value+"</strong>"+note;
  $("cards").append(el);
}
function panel(title,note="",wide=false){
  const el=document.createElement("section");
  if(wide)el.className="wide";
  el.innerHTML="<h2>"+title+"</h2>"+note;
  $("plots").append(el);
  return el;
}
function plot(el,traces,x={},y={},layout={}){
  const div=document.createElement("div");
  div.className="chart";
  el.append(div);
  const axis={gridcolor:"#253953",automargin:true,nticks:div.clientWidth<440?4:7,zeroline:false};
  Plotly.newPlot(div,traces,{
    paper_bgcolor:"transparent",plot_bgcolor:"transparent",font:{color:"#c1d2e8",size:11},
    margin:{l:30,r:18,t:12,b:34},colorway:colors,legend:{orientation:"h",y:-.22},
    xaxis:{...axis,...x},yaxis:{...axis,...y},...layout
  },{responsive:true,displayModeBar:false,scrollZoom:false});
  return div;
}
function lines(el,x,series,volume=false){
  const daily=String(x[0]).startsWith("2025");
  plot(el,Object.entries(series).map(([name,y])=>({
    x,y,name,type:"scatter",mode:x.length<32?"lines+markers":"lines",
    line:{width:2},fill:volume?"tozeroy":"none",
    hovertemplate:"%{x}<br>%{y:"+(volume?",d":".2f")+"}"+(volume?"":"%")+"<extra>"+name+"</extra>"
  })),daily?{type:"date",tickformat:"%d %b",...(x.length===1?{tickvals:x,tickmode:"array"}:{})}:
    {type:"category",tickmode:"array",tickvals:x.filter((_,i)=>el.clientWidth>480||i%3===0)},
    volume?{rangemode:"tozero"}:{ticksuffix:"%"},{hovermode:"x unified"});
}
function overview(){
  const m=+$("month").value;
  const days=data.days.filter(r=>!m||month(r[0])===m);
  const r=total(days.map(d=>d.slice(1)));
  const official=data.national.filter(n=>!m||m===n[0]);
  const n=total(official.map(a=>a.slice(1,4)));
  card("National Punctuality",pct(m?official[0][4]:ratio(n[1],n[0])),fmt(n[0])+" measurements");
  card("Arrival Punctuality",pct(arrival(r)),fmt(r[1])+" eligible");
  card("Major Arrival Delay Rate",pct(major(r)),fmt(r[3])+" major");
  card("Avg. Positive Arrival Delay",mean(r),"Positive delays only");
  card("Observations",fmt(r[0]),days.length+" service days");
  card("Observed Points",fmt(data.counts[m]),"Distinct points");
  const rows=official.map(([k])=>total(days.filter(d=>month(d[0])===k).map(d=>d.slice(1))));
  const x=official.map(([k])=>months[k-1]);
  lines(panel("Monthly punctuality","National and operational populations differ."),x,{
    National:official.map(a=>a[4]),Arrival:rows.map(arrival),Departure:rows.map(departure)});
  lines(panel("Major delay rates","Share of eligible events · 15+ minutes"),x,{
    Arrival:rows.map(major),Departure:rows.map(r=>ratio(r[6],r[4]))});
  lines(panel("Daily observations","Service date · 2025"),days.map(d=>d[0]),{Calls:days.map(d=>d[1])},true);
  panel("Annual findings · full 2025",`<p><b>February</b> had the highest major arrival rate (2.93%). October recorded the most major arrivals (54,547).</p>
  <p>EURST accounted for 10.94% of major arrivals and 1.37% of eligible arrivals. At Halle, EURST accounted for 3,567 of 6,663 major arrivals.</p>
  <p>Investigate Thursday and Friday at 18:00. Their combined rate reached 3.84%, against 2.34% outside these slots.</p>
  <b>National punctuality after neutralization · ${pct(ratio(total(data.national.map(a=>a.slice(1,4)))[2],total(data.national.map(a=>a.slice(1,4)))[0]))}</b>`);
}
function ranking(groups,select){
  const el=panel("Top 10 "+(select?"points":"relations"),"Major arrival rate · minimum 1,000 eligible arrivals");
  const top=[...groups].filter(([k,r])=>k.trim() && r[1]>=1000)
    .sort(([a,r],[b,s])=>major(s)-major(r)||s[1]-r[1]||a.localeCompare(b,"en")).slice(0,10);
  if(!top.length)el.append(document.createElement("p"),"No qualifying groups");
  for(const [name,r] of top){
    const row=document.createElement(select?"button":"div");
    row.className="rank";
    row.style.setProperty("--bar",100*major(r)/(major(top[0][1])||1)+"%");
    row.innerHTML="<span></span><b>"+pct(major(r))+"</b>";
    row.firstChild.textContent=name;
    row.title=fmt(r[3])+" / "+fmt(r[1]);
    if(select)row.onclick=()=>select(name);
    el.append(row);
  }
}
function detail(el,prompt,entries){
  const box=document.createElement("div");
  box.id="detail";
  el.append(box);
  const menu=document.createElement("select"), out=document.createElement("span");
  menu.setAttribute("aria-label",prompt);
  out.setAttribute("aria-live","polite");
  menu.add(new Option(prompt,""));
  for(const key of entries.keys())menu.add(new Option(key,key));
  box.append(menu,out);
  menu.onchange=()=>out.textContent=entries.get(menu.value)||"";
  return key=>{menu.value=key;menu.onchange()};
}
function operations(allowed){
  const rows=data.days.filter(([d,i])=>matches("month",month(d))&&allowed[i]);
  if(!rows.length)return empty();
  const days=combine(rows,r=>r[0],2);
  const r=total([...days.values()]);
  card("Arrival Punctuality",pct(arrival(r)),fmt(r[1])+" eligible");
  card("Departure Punctuality",pct(departure(r)),fmt(r[4])+" eligible");
  card("Major Arrival Delay Rate",pct(major(r)),fmt(r[3])+" major");
  card("Mean Positive Arrival Delay",mean(r),fmt(r[8])+" positive arrivals");
  const slots=combine(data.slots.filter(([m,i])=>matches("month",m)&&allowed[i]),r=>r[2]*24+r[3],4);
  const el=panel("Major arrivals by scheduled hour","Service weekday · Grey below 100 eligible · Teal <2% · Blue 2–<4% · Amber ≥4%");
  const hours=Array.from({length:24},(_,i)=>String(i).padStart(2,"0")+":00");
  const entries=new Map();
  const z=weekdays.map((day,d)=>hours.map((hour,h)=>{
    const cell=slots.get((d+1)*24+h);
    if(!cell)return null;
    const [n,b]=cell,v=ratio(b,n);
    entries.set(day+" "+hour,pct(v)+" · "+fmt(b)+" major / "+fmt(n)+" eligible"+(n<100?" · Low sample size":""));
    return shade(n,v,100);
  }));
  const chart=plot(el,[{type:"heatmap",x:hours,y:weekdays,z,zmin:0,zmax:3,
    text:weekdays.map(d=>hours.map(h=>entries.get(d+" "+h))),
    hovertemplate:"%{y} %{x}<br>%{text}<extra></extra>",hoverongaps:false,
    showscale:false,colorscale:colors.map((c,i)=>[i/3,c]),xgap:2,ygap:2}],
    {type:"category",tickmode:"array",tickvals:hours.filter((_,i)=>i%(el.clientWidth<500?6:3)===0)},
    {autorange:"reversed",nticks:7});
  const select=detail(el,"Select a time slot",entries);
  chart.on("plotly_click",({points:[p]})=>select(p.y+" "+p.x));
  ranking(combine(rows,a=>data.pairs[a[1]][0]||"",2));
  lines(panel("Daily punctuality","By service date"),[...days.keys()],{
    Arrival:[...days.values()].map(arrival),Departure:[...days.values()].map(departure)});
  plot(panel("Reported arrival delays","Share of all observations, including missing reports"),
    [{type:"bar",orientation:"h",y:["Early","0 s","1–359 s","6–<15 min","15+ min","Missing"],
      x:r.slice(9).map(v=>ratio(v,r[0])),customdata:r.slice(9),marker:{color:[...colors.slice(0,2),"#88baf5","#f9cb78",colors[2],colors[3]]},
      hovertemplate:"%{x:.2f}% · %{customdata:,d}<extra></extra>"}],{ticksuffix:"%"},{autorange:"reversed",type:"category",nticks:6});
}
function network(allowed){
  const rows=data.rows.filter(([m,i,k])=>matches("month",m)&&allowed[i]&&matches("point",data.points[k][0]));
  if(!rows.length)return empty();
  const grouped=combine(rows,r=>r[2],3);
  const groups=new Map(),entries=new Map(),dots=[];
  const annual=!$("month").value&&!$("relation").value&&!$("point").value;
  for(const [k,[calls,n,b]] of [...grouped].sort(([a],[c])=>a-c)){
    const [name,x,y]=data.points[k],v=ratio(b,n);
    groups.set(name,[calls,n,null,b]);
    entries.set(name,fmt(calls)+" calls · "+fmt(b)+" major / "+fmt(n)+" eligible · "+pct(v)
      +(annual&&n>=50000&&v>=4?" · Annual priority":n<1000?" · Below ranking minimum":""));
    if(n)dots.push({name,x,y,n,v,color:colors[shade(n,v,1000)]});
  }
  const [calls,n,b]=total([...grouped.values()]);
  card("Observed Points",fmt(groups.size));
  card("Observations",fmt(calls));
  card("Eligible Arrivals",fmt(n));
  card("Major Arrival Delay Rate",pct(ratio(b,n)),fmt(b)+" major");
  const map=panel("Operational points · schematic","Grey below 1,000 eligible · Teal <2% · Blue 2–<4% · Amber ≥4%");
  function scatter(el,list,geo){
    if(!list.length){el.append(document.createElement("p"),"No qualifying arrivals");return}
    const line={dash:"dot",color:colors[2],width:1.5};
    const chart=plot(el,[{mode:"markers",type:"scatter",x:list.map(p=>geo?p.x:p.n),y:list.map(p=>geo?p.y:p.v),
      customdata:list.map(p=>p.name),text:list.map(p=>p.name+"<br>"+entries.get(p.name)),
      hovertemplate:"%{text}<extra></extra>",marker:{color:list.map(p=>p.color),opacity:.8,
        size:list.map(p=>geo?5+Math.sqrt(p.n)/40:9)}}],
      geo?{range:[2.4,6.5],visible:false}:{rangemode:"tozero",tickformat:"~s"},
      geo?{range:[49.4,51.6],visible:false,scaleanchor:"x",scaleratio:1.57,constrain:"domain"}:
        {rangemode:"tozero",ticksuffix:"%"},
      geo?{margin:{t:5,b:5,l:5,r:5}}:{shapes:[
        {type:"line",line,x0:10000,x1:10000,yref:"paper",y0:0,y1:1},
        {type:"line",line,y0:4,y1:4,xref:"paper",x0:0,x1:1}]});
    chart.on("plotly_click",e=>select(e.points[0].customdata));
  }
  scatter(map,dots,true);
  const select=detail(map,"Select a point",entries);
  if(groups.size===1)select([...groups.keys()][0]);
  ranking(groups,select);
  const el=panel("Eligible arrivals × major delay rate","Minimum 1,000 eligible · Review lines at 10,000 arrivals and 4%");
  scatter(el,dots.filter(p=>p.n>=1000),false);
  panel("How to read the network",`<p>Delays can originate upstream of the point where they were observed. Marker size reflects eligible arrivals. The December 2026 reference provides schematic locations.</p>
    <p>The general screen starts at 10,000 eligible arrivals and a 4% major rate. The annual priority list requires 50,000 arrivals and at least 4% across all of 2025.</p>
    <b>${annual?dots.filter(p=>p.n>=50000&&p.v>=4).map(p=>p.name).join(" · "):"Reset filters for the annual list."}</b>`);
}
function empty(){$("status").textContent="No observations for this selection. Change a filter or reset."}
function render(){
  document.querySelectorAll(".chart").forEach(div=>Plotly.purge(div));
  $("plots").replaceChildren();
  $("cards").replaceChildren();
  $("status").textContent="";
  if(!page)return overview();
  const allowed=data.pairs.map(([r,d])=>matches("relation",label(r))&&(page===2||matches("direction",label(d))));
  if(page===1)operations(allowed);
  else network(allowed);
}
openPage(0);
