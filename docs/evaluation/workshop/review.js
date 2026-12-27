const labels=['Accept','Revise','Reject','Unsure'];
const roles=['Finance','Procurement','Transparency','Data and digital','Architecture','Information governance','Supplier perspective','Other'];
const empty=s=>({id:s.focusNode,answer:'',evidence:'',revealed:false,verdict:'',reason:''});
function complete(r){return r.revealed && !!r.verdict && !!r.reason.trim()}
function ready(r){return !!r.answer.trim() && !!r.evidence.trim()}
async function readReview(f){
    if(f.size>1000000)throw Error();
    const x=JSON.parse(await f.text());
    if(typeof x.reviewId!=='string'||!/^[0-9a-f]{32}$/.test(x.reviewId)||x.format!=='wcc-gold-review.v1'||x.version!==D.version||x.goldRevision!==D.branch||x.goldSha256!==D.goldSha256||
       !Array.isArray(x.cases)||x.cases.length!==total||![...roles,''].includes(x.role)) throw Error();
    const checked=steps.map((s,i)=>{
      const r=x.cases[i];
      if(r.id!==s.focusNode||typeof r.revealed!=='boolean'||![...labels,''].includes(r.verdict)||
        ![r.answer,r.evidence,r.reason].every(v=>typeof v==='string'&&v.length<=4000)||
        (r.revealed?!ready(r):r.verdict||r.reason)) throw Error();
      return Object.fromEntries(Object.keys(empty(s)).map(k=>[k,r[k]]));
    });
    return {checked,role:x.role,reviewId:x.reviewId};
}
