const $=s=>document.querySelector(s);
const E=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const pct=v=>(v*100).toFixed(1)+'%';
let data=null,position={x_m:0,y_m:12};
$('#session').value=new Intl.DateTimeFormat('en-CA',{timeZone:'America/Toronto',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
function table(id,headers,rows){$(id).innerHTML='<div class="table-wrap"><table><thead><tr>'+headers.map(h=>'<th>'+E(h)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(v=>'<td>'+E(v)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';}
function compare(){const a=$('#sessionA').value,b=$('#sessionB').value;const rows=[];
 for(const left of data.groups.filter(r=>r.session===a)){const right=data.groups.find(r=>r.session===b&&r.drill===left.drill&&r.foot===left.foot&&r.distance_band===left.distance_band);if(right)rows.push([left.drill,left.foot,left.distance_band,left.hits+'/'+left.attempts+' · '+pct(left.rate),right.hits+'/'+right.attempts+' · '+pct(right.rate),((right.rate-left.rate)*100).toFixed(1)+' pp',pct(left.lower)+'–'+pct(left.upper),pct(right.lower)+'–'+pct(right.upper)]);}
 $('#comparisonNote').textContent=!a||!b||a===b?'Choose two different sessions to compare matched groups.':rows.length+' matched groups. Unmatched drills are omitted; the interval columns show how uncertain each rate is.';
 table('#comparison',['Drill','Foot','Distance','Earlier','Later','Change','Earlier 95% interval','Later 95% interval'],a!==b?rows:[]);}
async function load(){const source=$('#source').value;const r=await fetch('/api/shots?source='+source);data=await r.json();if(!r.ok)throw new Error(data.error);
 $('#sourceNotice').textContent=data.simulated?'Demonstration data: both sessions are simulated. Switch to My records to start your own log.':'Your local records. No demonstration attempts are mixed into this file.';
 $('#saveShot').disabled=data.simulated;$('#export').href='/api/export?source='+source;const hits=data.shots.reduce((n,s)=>n+s.on_target,0);
 $('#cards').innerHTML=[['Shots',data.shots.length],['Sessions',data.sessions.length],['On target',hits],['Data source',data.simulated?'Simulated':'Personal']].map(r=>'<section class="card"><span>'+r[0]+'</span><strong>'+r[1]+'</strong></section>').join('');
 for(const id of ['#sessionA','#sessionB'])$(id).innerHTML=data.sessions.map(s=>'<option>'+E(s)+'</option>').join('');
 $('#sessionA').value=data.sessions[0]||'';$('#sessionB').value=data.sessions.at(-1)||'';
 table('#summary',['Session','Drill','Foot','Distance','On target','Rate','95% Wilson interval'],data.groups.map(r=>[r.session,r.drill,r.foot,r.distance_band,r.hits+'/'+r.attempts,pct(r.rate),pct(r.lower)+'–'+pct(r.upper)]));
 $('#shotMarks').innerHTML=data.shots.filter(s=>s.x_m!=null).map(s=>'<circle cx="'+((s.x_m+34)*10)+'" cy="'+(s.y_m*10)+'" r="4" fill="'+(s.on_target?'#e7f2bd':'#f6af95')+'" opacity=".6"/>').join('');compare();}
$('#pitch').addEventListener('click',e=>{const p=$('#pitch').createSVGPoint();p.x=e.clientX;p.y=e.clientY;const q=p.matrixTransform($('#pitch').getScreenCTM().inverse());const x=Math.max(-34,Math.min(34,q.x/10-34)),y=Math.max(0,Math.min(52,q.y/10));position={x_m:Number(x.toFixed(2)),y_m:Number(y.toFixed(2))};$('#distance').value=Math.hypot(x,y).toFixed(1);$('#position').setAttribute('cx',(x+34)*10);$('#position').setAttribute('cy',y*10);$('#positionNote').textContent='Position: '+x.toFixed(1)+' m across, '+y.toFixed(1)+' m from the goal line.';});
$('#distance').addEventListener('input',()=>{position={x_m:null,y_m:null};$('#positionNote').textContent='Manual distance: no pitch coordinates will be stored.';});
$('#shotForm').addEventListener('submit',async e=>{e.preventDefault();try{const payload={session:$('#session').value,distance_m:Number($('#distance').value),drill:$('#drill').value,foot:$('#foot').value,on_target:Number($('#outcome').value),...position};const r=await fetch('/api/shots?source=personal',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});const d=await r.json();if(!r.ok)throw new Error(d.error);await load();$('#message').textContent='Saved to your personal session log.';}catch(error){$('#message').textContent=error.message;}});
$('#source').addEventListener('change',()=>load().catch(e=>$('#message').textContent=e.message));$('#sessionA').addEventListener('change',compare);$('#sessionB').addEventListener('change',compare);
load().catch(e=>$('#message').textContent=e.message);
