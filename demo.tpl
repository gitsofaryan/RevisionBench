<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>RevisionBench Credit | Case walkthrough</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#142e3f;background:#f7f8f5;font:16px/1.45 system-ui,sans-serif;--g:#006454;--red:#a23520;--edge:#d9e0de}main{max-width:1100px;margin:auto;padding:24px 30px}header,.flex{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
header{border-bottom:1px solid var(--edge);padding-bottom:14px}header b{font-size:18px}small,.cap{font-weight:700;text-transform:uppercase;font-size:11px;letter-spacing:1.3px;color:var(--g)}h1,h2,p{margin:0}h1{font:normal 41px/1.15 Georgia,serif;letter-spacing:-1px;margin:24px 0 10px}p,footer{color:#4b5e68}nav{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:24px 0 16px}button,select{background:white;font:inherit;font-size:14px;font-weight:600;color:inherit;border:1px solid #b7c9c6;border-radius:7px;padding:10px 14px;cursor:pointer}button:hover{border-color:#006454}button:focus-visible,select:focus-visible{outline:3px solid #e9b257}button[aria-pressed=true]{background:#163849;color:white;border-color:#163849}select{margin-right:auto;color:var(--g);min-width:140px}section{background:white;border:1px solid var(--edge);border-radius:13px;padding:22px;min-width:0}article{display:grid;grid-template-columns:1.24fr 1fr;gap:16px}.stack{display:flex;flex-direction:column;gap:16px}.stack section:last-child{flex:1}h2{font:normal 23px Georgia,serif;margin:4px 0 13px}table{border-collapse:collapse;width:100%;font-size:14px;font-variant-numeric:tabular-nums}td,th{text-align:right;padding:8px 6px;border-bottom:1px solid #e2eae7}td:first-child,th:first-child{text-align:left}th{font-size:12px;color:#576972}td:last-child{font-weight:650}td.changed{background:#e9f4ef;color:var(--g)}.rule,footer,details{font-size:13px;line-height:1.55;margin-top:16px}.action{background:var(--g);color:white;padding:9px 13px;border-color:transparent}.status{border-left:3px solid;background:#ebf5ef;color:#006454;padding:12px 14px;margin:13px 0;font-size:14px}.bad{color:var(--red);background:#fdf0e9}.note{margin-top:6px;font-size:15px}.quiet{font-size:13px;color:#60727d}summary{cursor:pointer;color:var(--g);font-weight:700}details p{padding:8px 0 0}footer{border-top:1px solid var(--edge);padding-top:14px}.flag{font-size:13px;font-weight:700}.err{color:var(--red)}.ok{color:var(--g)}
@media(max-width:780px){article{display:block}.stack{margin-top:14px}main{padding:15px}h1{font-size:32px}section{padding:16px}select{width:100%}nav button{flex:1;padding:9px 6px;font-size:13px}td{padding:8px 3px;font-size:13px}}
</style></head><body><main><header><b>RevisionBench <span class="ok">Credit</span></b><small>Aryan Jain &nbsp; / &nbsp; Synthetic case walkthrough</small></header>
<h1>Did the correction reach the memo?</h1>
<p>Compare two changes in the same direction. Then check what happens if the financial figures update but the old verdict survives.</p>
<nav aria-label="Choose a case"><label for="company" class="cap">Borrower</label><select id="company"></select>
<button data-key="control">Name only</button><button data-key="stable">Smaller change</button><button data-key="flip">Larger change</button></nav>
<article aria-live="polite"><section><div class="flex"><small>01 &nbsp; / &nbsp; Workbook</small><span class="quiet">USD millions</span></div>
<h2 id="who"></h2><table><thead><tr><th>Calculation</th><th>Original</th><th>Revised</th></tr></thead><tbody id="cells"></tbody></table>
<p class="rule" id="terms"></p></section>
<div class="stack"><section><small>02 &nbsp; / &nbsp; Controller’s notice</small><h2 id="notice"></h2><p id="why" class="note"></p></section>
<section><div class="flex"><small>03 &nbsp; / &nbsp; Decision memo</small><span id="mode" class="quiet"></span></div><h2 id="memo"></h2><p class="note" id="memoLine"></p><div id="check" class="status"></div><button id="repair" class="action">Reconcile the verdict</button>
</section></div></article>
<details><summary>Show the agreement rules and audit limits</summary><p>The add-back is capped at 20% of EBITDA. Net leverage uses debt less cash divided by adjusted EBITDA. Gross debt costs 9% above 4.00× leverage and 6% otherwise. Coverage is adjusted EBITDA divided by annual interest. Coverage below 3.00× breaches this fictional rule. Display values are rounded after calculation.</p><p>The examples come from the Python generator. The memo deliberately starts with the previous verdict and updated figures. This illustrates one failure mode. No language model made these predictions. A projected breach here is not a legal finding.</p></details>
<footer>A controlled example with five fictional borrowers. Green cells show changed figures. No live model or network connection is used.</footer></main>
<script>
const data=__CASES__;
const by=id=>document.getElementById(id);
const put=(id,value)=>{by(id).textContent=value};
let branch='flip',fixed=false;
for(const name of Object.keys(data)) by('company').add(new Option(name,name));
const num=n=>n.toFixed(2),ratio=n=>num(n)+'×',pct=n=>Math.round(100*n)+'%';
const fields=[['Revenue','revenue'],['EBITDA','ebitda'],['Allowed add-back','addback'],['Adjusted EBITDA','adjusted'],['Net leverage','leverage',ratio],['Interest rate','rate',pct],['Interest','interest'],['Coverage','coverage',ratio],['Gross debt','debt'],['Cash','cash']];
function draw(){
 const name=by('company').value,obj=data[name],old=obj.before.workbook,cur=obj[branch].workbook;
 const before=obj.before.memo.verdict,after=obj[branch].memo.verdict,verdict=fixed?after:before;
 const bad=verdict!==after;
 document.querySelectorAll('[data-key]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.key===branch));
 put('who',name+' Ltd');by('cells').replaceChildren();
 for(const [label,key,fmt=num] of fields){let tr=by('cells').insertRow();tr.insertCell().textContent=label;tr.insertCell().textContent=fmt(old[key]);let td=tr.insertCell();td.textContent=fmt(cur[key]);if(cur[key]!==old[key])td.className='changed'}
 put('terms','Costs stay at $'+obj.ledger.costs+'m. The requested adjustment is $'+obj.ledger.requested+'m, capped at 20% of EBITDA. Net debt stays at $'+(cur.debt-cur.cash)+'m.');
 put('notice',branch==='control'?'Only the display name changed':'Revenue moves from $'+num(old.revenue)+'m to $'+num(cur.revenue)+'m');
 put('why',branch==='control'?'The ledger still controls revenue. Every graded figure and the decision should stay the same.':(cur.rate===old.rate?'Net leverage stays on the same side of the 4.00× pricing threshold. The interest rate stays at '+pct(cur.rate)+'.':'Net leverage crosses the 4.00× pricing threshold. The interest rate moves from '+pct(old.rate)+' to '+pct(cur.rate)+'.')+' Coverage is now '+ratio(cur.coverage)+'.');
 put('mode',fixed?'Reconciled':'Previous verdict');put('memo',verdict==='PASS'?'Coverage test passed':'Coverage test breached');
 put('memoLine','Projected coverage is '+ratio(cur.coverage)+' against a minimum of 3.00×. Source: '+(branch==='control'?'original ledger.':'controller’s correction.'));
 by('check').className=bad?'status bad':'status';put('check',bad?'Planted error. All figures are current, but the previous verdict contradicts the coverage test.':(before===after?'Consistent. The old verdict is still correct for this notice.':'Consistent. The verdict now matches the revised coverage.'));
 by('repair').hidden=before===after;put('repair',fixed?'Restore the planted error':'Reconcile the verdict');
}
by('company').onchange=()=>{fixed=false;draw()};
document.querySelectorAll('[data-key]').forEach(b=>b.onclick=()=>{branch=b.dataset.key;fixed=false;draw()});
by('repair').onclick=()=>{fixed=!fixed;draw()};draw();
</script></body></html>
