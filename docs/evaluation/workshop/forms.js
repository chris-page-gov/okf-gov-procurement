// The public reader records only which answers have been opened in this tab.
const feedbackUrl=/* FORM_URL */;
const pair=[0,4];
const opened=new Set();
const others=steps.map((s,i)=>i).filter(i=>!pair.includes(i));

function menuItem(i){
  const selected=i===pos?' aria-current="step"':'';
  const seen=opened.has(i)?'<span aria-label="Answer viewed">✓</span>':'';
  return '<button data-go="'+i+'"'+selected+'><b>'+pad(i+1)+'</b>'+esc(steps[i].title)+seen+'</button>';
}

function mobileGroup(label,indices){
  return '<optgroup label="'+label+'">'+indices.map(i=>
    '<option value="'+i+'">'+pad(i+1)+' · '+esc(steps[i].title)+(opened.has(i)?' ✓':'')+'</option>'
  ).join('')+'</optgroup>';
}

function nav(){
  const seen=pair.filter(i=>opened.has(i)).length;
  $('nav').innerHTML='<div class="prog"><strong id="progressText">WCC review</strong>'+
    '<progress aria-label="WCC answers viewed" value="'+seen+'" max="2"></progress>'+
    '<div class="small">'+seen+' of 2 answers viewed</div></div>'+
    '<div class="chosen">'+pair.map(menuItem).join('')+'</div>'+
    '<h3>Other examples</h3>'+others.map(menuItem).join('');
  $('count').textContent=pair.includes(pos)?seen+' / 2':'';
  $('count').setAttribute('aria-label',seen+' of 2 WCC answers viewed');
  $('jump').innerHTML=mobileGroup('WCC review',pair)+mobileGroup('Other examples',others);
  $('jump').value=String(pos);
}

function intro(){
  if(!pair.includes(pos))return '<div class="brief">This example is for discussion. The WCC feedback form covers cases 1 and 5.</div>';
  return '<div class="brief"><b>WCC review · about 20 minutes</b>'+
    '<p>Consider cases 1 and 5, then give feedback on both in Microsoft Forms.</p></div>';
}

function feedbackPanel(){
  const next=pos===0?4:0;
  const ready=opened.has(next);
  const goLabel=(ready?'Revisit case ':'Go to case ')+(next+1);
  const goButton='<button id="to'+(next+1)+'" data-go="'+next+'" class="'+(ready?'pair':'primary')+'">'+goLabel+'</button>';
  const formLink='<a id="feedback" class="formLink'+(ready?' primary':'')+'" href="'+esc(feedbackUrl)+
    '" target="_blank" rel="noopener noreferrer" referrerpolicy="no-referrer" aria-describedby="formNote">'+
    'Give feedback in Microsoft Forms <span aria-hidden="true">↗</span></a>';
  const note=ready?'Choose a verdict for each case and add any comments in the form.':
    'Try case '+(next+1)+' before submitting, or choose “I did not try this case” in the form.';
  return '<section class="handover" aria-labelledby="feedbackTitle">'+
    '<h2 id="feedbackTitle">One response for both cases</h2><p>'+note+'</p>'+
    '<div class="row">'+(ready?formLink+goButton:goButton+formLink)+'</div>'+
    '<p class="small" id="formNote">Opens in a new tab. Sign in with your WCC account. You can submit once. Leave out names and internal details.</p></section>';
}

function moreCases(){
  const next=others[others.indexOf(pos)+1];
  return '<div class="actions"><button data-go="0">Back to the WCC review</button>'+
    (next===undefined?'':'<button data-go="'+next+'">Next example</button>')+'</div>';
}

function render(focus='title'){
  const s=steps[pos], invited=pair.includes(pos), revealed=opened.has(pos);
  nav();
  $('page').innerHTML=evidence(s,nodes[pos],intro())+
    (revealed?goldPanel(s)+(invited?feedbackPanel():moreCases()):
      '<div class="reflect"><div><h3>What would you say?</h3>'+
      '<p>Decide which evidence you would use, then compare your answer with ours.</p></div>'+
      '<button class="primary" id="reveal">Reveal Gold answer</button></div>'+
      (invited?'':moreCases()));
  if($('reveal')) $('reveal').onclick=()=>{opened.add(pos);render('gold')};
  setupSearch();
  focusPage(focus);
}

$('help').onclick=()=>show('How to take part',
  '<ol><li>Read case 1 and decide what you would say. Use <b>Reveal Gold answer</b> to see the proposal and how it applies.</li>'+
  '<li>Select <b>Go to case 5</b> and do the same. Try the search with and without item codes.</li>'+
  '<li>Select <b>Give feedback in Microsoft Forms</b>. Use one submission for both cases. Choose a verdict for each and add comments if useful.</li></ol>'+
  '<p>You only enter feedback in the form. The ticks here show which answers you have viewed in this tab. They reset on refresh.</p>'+
  '<p>Anyone can explore all ten cases. Only WCC colleagues can respond to the form.</p>'+
  '<details><summary>Terms used in the cases</summary><p>CPV means Common Procurement Vocabulary. A buyer uses its codes to describe what they intend to buy. A finance account groups accounting entries. A pipeline lists plans. A notice reports a stage in a procurement. A release is a version of published data.</p></details>');
$('privacy').onclick=()=>show('Privacy and feedback',
  '<p>This public walkthrough collects no answers. It sends no review data to the form. '+
  link('GitHub Pages','https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages#data-collection')+
  ' logs visitor IP addresses for security. Source links open other sites.</p>'+
  '<p>Microsoft Forms checks your WCC sign-in and accepts one response for both cases. The form is set to leave names and email addresses out of the responses.</p>'+
  '<p>Only submit public information. Comments can identify people, so leave out names, personal details and unpublished council information.</p>');
