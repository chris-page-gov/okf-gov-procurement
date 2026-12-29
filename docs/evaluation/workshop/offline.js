let reviews=steps.map(empty), role='', dirty=false;
let reviewId=Array.from(crypto.getRandomValues(new Uint8Array(16)),b=>b.toString(16).padStart(2,'0')).join('');
function count(){return reviews.filter(complete).length}
function nav(){
  $('nav').innerHTML='<div class="prog"><strong id="progressText">'+count()+' of '+total+' reviewed</strong><progress aria-labelledby="progressText" value="'+count()+'" max="'+total+'"></progress></div>'+
    D.layers.map(layer=>'<h3>'+esc(layer.name)+'</h3>'+nodes.map((n,i)=>n.layer!==layer.id?'':'<button data-go="'+i+'" '+(i===pos?'aria-current="step"':'')+'><b>'+pad(i+1)+'</b>'+esc(n.label)+(complete(reviews[i])?'<span aria-label="Reviewed">✓</span>':'')+'</button>').join('')).join('');
  $('count').textContent=count()+' / '+total;
  $('jump').innerHTML=nodes.map((n,i)=>'<option value="'+i+'">'+pad(i+1)+' · '+esc(n.label)+(complete(reviews[i])?' ✓':'')+'</option>').join('');
  $('jump').value=String(pos);
}
function field(id,label,value,placeholder){
  return '<label for="'+id+'">'+label+'</label><textarea autocomplete="off" spellcheck="false" autocorrect="off" id="'+id+'" maxlength="4000" rows="2" placeholder="'+esc(placeholder)+'">'+esc(value)+'</textarea>';
}
function render(focus='title'){
  const i=pos, s=steps[i], g=s.gold, n=nodes[i], r=reviews[i];
  nav();
  const intro=((i===0||i===4)&&!r.revealed?'<div class="brief"><b>Try cases 1 and 5 in about 20 minutes.</b> Give your own answer, then challenge the proposed “Gold” answer. Use the case buttons to stay in this tab.</div>':'');
  $('page').innerHTML=evidence(s,n,intro)+
    (r.revealed?
      '<div class="box"><h3>Your first answer</h3><p class="proof">'+esc(r.answer)+'</p><h3>Your evidence or uncertainty</h3><p class="proof">'+esc(r.evidence)+'</p></div>'+
      goldPanel(s)+
      '<fieldset><legend>Would you use the original Gold answer in your work?</legend><div class="compact">'+labels.map(v=>'<label><input type="radio" name="verdict" value="'+v+'" '+(r.verdict===v?'checked':'')+'>'+v+'</label>').join('')+'</div></fieldset>'+
      field('reason','Why? <span>Give your correction, supporting source or outstanding question.</span>',r.reason,'What should we keep or change?')+
      '<p class="small" id="status" aria-live="polite"></p>':
      '<h2>Your judgement</h2><p class="small" style="margin-bottom:9px"><b>Your answers stay in this tab.</b> Save review downloads a file to your device. Nothing is submitted. Leave out personal or unpublished information. <button class="link" id="privacy" type="button">Privacy and saving</button></p>'+
      '<p class="small" style="margin-bottom:9px">Complete both boxes before revealing the answer. Your first response then stays fixed.</p>'+
      field('answer','What would you tell your colleague?',r.answer,'Use your own words. Say if you cannot decide.')+
      field('evidence','Which evidence did you use or what is missing?',r.evidence,'Name a record, field, rule or gap. Leave out names of staff and internal details.'))+
    '<div class="actions"><div>'+(i>0?'<button data-go="'+(i-1)+'">Previous</button>':'')+
    (i<total-1?'<button data-go="'+(i+1)+'">Next case</button>':'<button id="finish">My review</button>')+
    (i===0?'<button id="to5" class="pair" data-go="4">Go to case 5</button>':i===4?'<button id="to1" class="pair" data-go="0">Go to case 1</button>':'')+'</div>'+
    (!r.revealed?'<button class="primary" id="reveal">Reveal Gold answer</button>':'<button class="primary" id="report">Review and save</button>')+'</div>';
  function update(){
    if(!r.revealed) $('reveal').disabled=!ready(r);
    else $('status').textContent=complete(r)?'Review recorded in this tab. Save to keep it.':'Choose a verdict and explain it to complete this review.';
  }
  function change(key,value){
    const before=complete(r);
    r[key]=value; dirty=true; update();
    if(before!==complete(r)) nav();
  }
  $('page').querySelectorAll('textarea').forEach(t=>t.oninput=()=>change(t.id,t.value));
  $('page').querySelectorAll('input[name=verdict]').forEach(t=>t.onchange=()=>change('verdict',t.value));
  if($('privacy')) $('privacy').onclick=privacy;
  if($('reveal')) $('reveal').onclick=()=>{if(ready(r)){r.revealed=true;dirty=true;render('gold')}};
  setupSearch();
  if($('finish')) $('finish').onclick=summary;
  if($('report')) $('report').onclick=summary;
  update();
  focusPage(focus);
}

function privacy(){
  show('Privacy and saving','<p>The walkthrough keeps your answers, reasons and optional perspective in this tab. It has no submission service or analytics. It does not put your answers in the web address, cookies or site storage.</p>'+
    '<p>Save review downloads a plain JSON file containing your responses, a random review reference and a time stamp. Store it privately. Load saved review reads a file on your device. Check the download before closing this tab or refreshing.</p>'+
    '<p>Use public information only. Leave out names and internal details. If you choose to share feedback, send it directly to the organiser using an agreed private channel. Keep review files out of GitHub.</p>'+
    '<p>When you visit the public site, '+link('GitHub Pages','https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages#data-collection')+' logs your IP address for security. Following a source link opens another site with its own privacy arrangements.</p>');
}
function controls(){
  $('restore').onclick=()=>$('load').click();
  $('download').onclick=download;
}
const buttons='<div class="row" style="margin:16px 0"><button class="primary" id="download">Download JSON</button><button id="restore">Load saved review</button></div><p role="alert" class="warn" id="error"></p><p id="saveDialog" role="status"></p>';
function summary(){
  show('My review','<p><strong>'+count()+' of '+total+' reviewed</strong>. A review needs your first answer, evidence, verdict and reason. Partial responses are saved too.</p>'+
    '<p>'+labels.map(v=>v+' '+reviews.filter(r=>complete(r)&&r.verdict===v).length).join(' · ')+'</p>'+
    '<p><label for="role">Your perspective</label> <select id="role"><option value="">Optional</option>'+roles.map(v=>'<option '+(role===v?'selected':'')+'>'+v+'</option>').join('')+'</select></p>'+
    buttons+'<p class="small">Save to an approved location. Share feedback only through an agreed private WCC channel. Nothing is sent automatically. <button class="link" id="privacyReview">Privacy and saving</button></p>'+
    nodes.map((n,i)=>'<div class="reviewrow"><button data-go="'+i+'">'+pad(i+1)+' · '+esc(n.label)+'</button><span>'+
      (complete(reviews[i])?esc(reviews[i].verdict):reviews[i].revealed?'Awaiting decision':reviews[i].answer||reviews[i].evidence?'Draft':'Unanswered')+'</span></div>').join(''));
  $('privacyReview').onclick=privacy;
  $('role').onchange=e=>{role=e.target.value;dirty=true};
  controls();
}
$('help').onclick=()=>{show('How to use this review',
  '<p>For a 20-minute review, start with case 1 and use Go to case 5 in the same tab. Both answers will be in one file. You can also choose any other cases you know.</p>'+
  '<ol><li>Read the three observations. Source links open in a new tab and require internet access.</li><li>Record your answer and evidence. To work independently across cases, use Next case before revealing any answers.</li><li>Reveal the proposed Gold answer. Compare the original wording with the example. Challenge either one.</li><li>Choose Accept if you would use it unchanged, Revise if a correction would make it usable, Reject if it could mislead or Unsure if you need evidence or advice. Explain why.</li><li>Use My review to add your perspective. Save before refreshing or closing. Load a file here to continue.</li></ol>'+
  '<details><summary>Terms used in the cases</summary><p>CPV means Common Procurement Vocabulary. A buyer uses its codes to describe what they intend to buy. A finance account groups accounting entries. A pipeline lists plans. A notice reports a stage in a procurement. A release is a version of published data. A mapping records how two categories relate, with evidence and limits.</p></details><p>Use public information only. Keep saved responses private. No response is a formal decision on rights, compliance or release.</p>'+buttons);controls()};
function download(){
  const snapshot={reviewId,format:'wcc-gold-review.v1',version:D.version,goldRevision:D.branch,goldSha256:D.goldSha256,
    savedUtc:new Date().toISOString(),role,completed:count(),cases:reviews.map((r,i)=>({...r,title:steps[i].title,source:pin(steps[i]),complete:complete(r)}))};
  const a=document.createElement('a');
  a.download='WCC-review-'+snapshot.savedUtc.replace(/\D/g,'').slice(0,14)+'.json';
  const url=URL.createObjectURL(new Blob([JSON.stringify(snapshot,null,2)+'\n'],{type:'application/json'}));
  a.href=url;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),30000);
  dirty=false;
  const msg=$('dialog').open?$('saveDialog'):$('saveNotice');
  if(msg){
    msg.textContent='Check your downloads for the review file. Keep it private.';
    setTimeout(()=>{msg.textContent=''},6000);
  }
}
$('load').onchange=async e=>{
  const f=e.target.files[0];e.target.value='';if(!f)return;
  try{
    const {checked,role:loadedRole,reviewId:loadedId}=await readReview(f);
    if(dirty&&!confirm('Replace your unsaved responses with this review?'))return;
    reviews=checked;role=loadedRole;reviewId=loadedId;dirty=false;render(null);summary();
  }catch{if($('error'))$('error').textContent='Cannot load this review. Choose a JSON file saved by this version. Your current answers have been kept.'}
};
$('results').onclick=summary;
$('save').onclick=download;
window.addEventListener('beforeunload',e=>{if(dirty){e.preventDefault();e.returnValue=true}});
