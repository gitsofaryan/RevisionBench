// Node smoke test for the generated demo's transitions. No browser required.
const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict');
const html=fs.readFileSync('RevisionBench-Credit-Demo.html','utf8');
const controls=['stable','flip','control'].map(key=>({dataset:{key},setAttribute(k,v){this[k]=v}}));
const nodes={};
for (const [,key] of html.matchAll(/id="(.*?)"/g)) nodes[key]={};
nodes.company.add=function(option){this.value??=option.value};
nodes.cells.replaceChildren=function(){this.items=[]};
nodes.cells.insertRow=function(){const row={cells:[],insertCell(){let x={};this.cells.push(x);return x}};this.items.push(row);return row};
const context={Option:function(t,v){this.value=v},document:{getElementById:k=>nodes[k],querySelectorAll:()=>controls}};
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],context);
const gold=JSON.parse(fs.readFileSync('answers.json','utf8'));
let count=0;
for (const [name,kind,arm,result] of gold){
 if(arm!=='revision')continue;
 nodes.company.value=name;nodes.company.onchange();
 controls.find(b=>b.dataset.key===kind).onclick();
 assert.equal(nodes.cells.items.length,10);
 assert.equal(nodes.cells.items[7].cells[2].textContent,result.workbook.coverage.toFixed(2)+'×');
 assert.equal(nodes.check.className==='status bad',kind==='flip');
 assert.equal(nodes.repair.hidden,kind!=='flip');
 if(kind==='flip')nodes.repair.onclick();
 assert.equal(nodes.check.className,'status');
 assert.equal(nodes.memo.textContent.endsWith('passed'),result.memo.verdict==='PASS');
 count++;
}
assert.equal(count,15);
console.log('15 simulated DOM cases including five repairs passed');
