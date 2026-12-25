let s='rest',armed=true,hist=[],timer;
const $=id=>document.getElementById(id),sim='Demo only: NO ALERT WAS SENT. In an emergency call 112.';
const get=u=>fetch(u).then(r=>r.json());
function done(t){clearInterval(timer);$('dlg').close();$('why').textContent=t;armed=false}
async function tick(){
 const r=await get('/api/reading?s='+s);
 $('hr').textContent=r.heart_rate;$('ox').textContent=r.spo2;$('st').textContent=r.steps;
 last=r;$('banner').textContent=r.level=='normal'?'All normal':'Needs attention: '+r.reasons.join('; ');
 $('banner').className=r.level=='normal'?'':'bad';
 if(r.level!=was&&r.level!='normal')logEvent(r.reasons.join('; '));was=r.level;
 $('lv').textContent=r.level;$('cards').classList.toggle('alert',r.level!='normal');
 hist=[...hist,r.heart_rate].slice(-60);
 $('stats').textContent='Heart rate, last minute: low '+Math.min(...hist)+', average '+Math.round(hist.reduce((a,b)=>a+b)/hist.length)+', high '+Math.max(...hist);
 $('trace').setAttribute('points',hist.map((v,i)=>i*10+','+(180-(v-40)*1.3)).join(' '));
 if(r.level=='urgent'&&armed&&!$('dlg').open){
  armed=false;let n=15;$('dlg').showModal();
  const show=()=>$('msg').textContent=r.reasons.join('; ')+'. Alerting in '+n+' s';
  show();timer=setInterval(()=>{n--;n>0?show():needHelp()},1000)}
}
$('dlg').addEventListener('cancel',e=>e.preventDefault());
function say(t,c){const p=document.createElement('p');p.textContent=t;p.className=c;
 $('chat').append(p);$('chat').scrollTop=$('chat').scrollHeight}
async function ask(){const q=$('q').value.trim();if(!q)return;$('q').value='';say(q,'me');
 try{say((await get('/api/ask?q='+encodeURIComponent(q))).answer,'')}
 catch(e){say('The bot is not reachable. In an emergency call 112.','')}}
let mine=[];try{mine=JSON.parse(localStorage.getItem('contacts'))||[]}catch(e){}
function save(){try{localStorage.setItem('contacts',JSON.stringify(mine))}catch(e){}drawContacts()}
function drawContacts(){$('mine').replaceChildren(...mine.map((c,i)=>{
 const d=document.createElement('div'),a=document.createElement('a'),x=document.createElement('button');
 d.className='card';a.className='call';a.href='tel:'+c.p;a.textContent=c.n+': '+c.p;
 x.textContent='Remove';x.onclick=()=>{mine.splice(i,1);save()};d.append(a,x);return d}))}
function addContact(){mine.push({n:$('cn').value,p:$('cp').value});$('cn').value=$('cp').value='';save()}
drawContacts();
let last=null,was='normal';
function logEvent(t){const tr=$('log').insertRow(0);tr.insertCell().textContent=new Date().toLocaleTimeString();
 tr.insertCell().textContent=t}
function needHelp(){const why=last?last.reasons:[];done('No message sent yet. Choose a contact.');sendPanel(why)}
function sendPanel(why){
 let msg='HealthGuard: I need help. '+why.join('; ')+(last?'. Demo readings (simulated): heart rate '+last.heart_rate+', oxygen '+last.spo2+'%':'');
 const render=()=>{$('links').replaceChildren(...mine.flatMap(c=>{
  let n=c.p.replace(/[^0-9]/g,'').replace(/^0+/,'');if(n.length==10)n='91'+n;
  return [['WhatsApp','https://wa.me/'+n+'?text='],['SMS','sms:+'+n+'?body=']].map(([label,url])=>{
   const a=document.createElement('a');a.className='btn';a.textContent=label+' '+c.n;a.target='_blank';
   a.href=url+encodeURIComponent(msg);a.onclick=()=>logEvent(label+' draft opened for '+c.n);return a})}));
  if(!mine.length)$('links').textContent='No contacts saved. Add them under Emergency contacts, or call 112.'};
 render();if(!$('send').open)$('send').showModal();
 navigator.geolocation?.getCurrentPosition(p=>{
  msg+='. My location: https://maps.google.com/?q='+p.coords.latitude+','+p.coords.longitude;render()});
}
get('/api/model').then(m=>{
 const mx=Math.max(...m.points.map(p=>p[0]));
 $('plot').innerHTML=m.points.map(p=>`<circle cx="${20+p[0]/mx*560}" cy="${300-(p[1]-40)*3.5}" r="3" fill="${p[2]<0?'#e4573d':'#0f8f78'}"/>`).join('');
 m.insights.forEach(t=>{const p=document.createElement('p');p.textContent=t;$('insights').append(p)})});
setInterval(tick,1000);
