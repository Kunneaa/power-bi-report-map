'use strict';
const $ = id => document.getElementById(id);
const pages = [
  ['Overview','Which changes deserve a closer look?', 'The top row gives the report context before the reader compares trends. Observed sales and availability belong together because a stockout can limit the amount sold.'],
  ['Products & stores','Where do high sales and stockouts overlap?', 'The table, matrix and scatter plot support different levels of comparison. I keep full-period summaries separate from measures that respond to date filters.'],
  ['Forecasts','How should we compare a seven-day forecast?', 'The report keeps the forecast origin, target date and evaluation group distinct. A forecast for one group needs actuals from the same population.'],
  ['Stockouts','When does availability become a constraint?', 'The matrix organizes stockouts by weekday and hour. The hourly pattern covers the full dataset, so it cannot establish the replenishment needs of one store.'],
  ['Priorities','Which products warrant a closer review?', 'I brought weekday patterns, location comparisons and a product scatter plot together. The view helps identify candidates for investigation. It cannot estimate the effect of an intervention.']
];
const palette = {Text:'text',Filter:'filter','KPI card':'kpi',Table:'table',Matrix:'table','Line chart':'chart','Bar chart':'chart','Column chart':'chart','Scatter plot':'chart'};
const hint='Select a component to see its type, position and size.';
function button(name,handler){
 const b=document.createElement('button');
 b.type='button';b.textContent=name;b.onclick=handler;return b;
}
function view(all,index){
 const page=all[index], counts={};
 $('number').textContent='Page 0'+(index+1)+' / 05';
 $('question').textContent=pages[index][1];
 $('reason').textContent=pages[index][2];
 $('info').textContent=hint;
 $('total').textContent=page.boxes.length+' report components';
 Array.from($('pages').children).forEach((el,i)=>el.setAttribute('aria-pressed',String(i===index)));
 $('canvas').replaceChildren(...page.boxes.map(([kind,x,y,w,h],idx)=>{
   counts[kind]=(counts[kind]||0)+1;
   const label=kind+' · '+w+' × '+h+' px · x '+x+', y '+y;
   const b=button(kind,()=>{
     $('info').textContent=label;
     for(const item of $('canvas').children)item.classList.toggle('chosen',b===item);
   });
   b.className=palette[kind];
   b.title=label;b.setAttribute('aria-label','Component '+(idx+1)+' · '+label);
   Object.assign(b.style,{left:100*x/page.width+'%',top:100*y/page.height+'%',width:100*w/page.width+'%',height:100*h/page.height+'%'});
   return b;
 }));
 $('kinds').replaceChildren(...Object.entries(counts).map(([name,n])=>{
   const row=document.createElement('div');
   const dot=document.createElement('i'),amount=document.createElement('strong');
   dot.className=palette[name];amount.textContent=n;
   row.append(dot,name,amount);
   return row;
 }));
}
async function start(){
 const res=await fetch('layout.json');
 if(!res.ok)throw Error('Layout unavailable');
 const all=await res.json();
 $('pages').replaceChildren(...pages.map(([label],i)=>button('0'+(i+1)+'  '+label,()=>{location.hash='page-'+(i+1);})));
 let activePage=-1;
 function select(){
   const m=location.hash.match(/^#page-([1-5])$/);
   const index=m?Number(m[1])-1:0;
   if(index===activePage)return;
   view(all,index);
   activePage=index;
 }
 window.addEventListener('hashchange',select);
 select();
}
start().catch(()=>{$('info').textContent='Could not load the report. Serve the docs folder over HTTP and refresh.';});
