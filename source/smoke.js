const {JSDOM}=require('/home/user/jt/node_modules/jsdom');
const fs=require('fs');
const html=fs.readFileSync(process.argv[2],'utf8');
const dom=new JSDOM(html,{runScripts:'dangerously',url:'https://example.test/',pretendToBeVisual:true});
const w=dom.window,d=w.document,$=id=>d.getElementById(id);
const errs=[];w.addEventListener('error',e=>errs.push(e.message));
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const press=k=>{const b=d.querySelector(`#pad button[data-k="${k}"]`);b.dispatchEvent(new w.Event('pointerdown',{bubbles:true}))};
(async()=>{
  console.log('pick on:',$('pick').classList.contains('on'));
  for(const [mode,op] of [['add',(a,b)=>a+b],['mul',(a,b)=>a*b]]){
    $(mode==='add'?'goAdd':'goMul').click();await sleep(50);
    console.log(mode,'home on:',$('home').classList.contains('on'),'title:',$('hTitle').textContent,'tiles:',d.querySelectorAll('.tbl').length,'heat cells:',$('heat').children.length);
    $('nextBtn').click();await sleep(20);
    let n=0;
    while($('quiz').classList.contains('on')&&n<60){
      const [a,,b]=$('qText').textContent.split(' ');const ans=String(op(+a,+b));
      // answer the 3rd one wrong first, then retype
      if(n===2){press(ans.length>1?'9':'0');if(ans.length>1)press('9');await sleep(10);console.log(' wrong hint:',$('hint').textContent);for(const c of ans)press(c);}
      else for(const c of ans)press(c);
      await sleep(800);n++;
    }
    console.log(' results on:',$('results').classList.contains('on'),'title:',$('rTitle').textContent,'right:',$('rRight').textContent,'msg:',$('rMsg').textContent,'next:',$('rNext').textContent);
    $('rHome').click();await sleep(20);
    console.log(' next up now:',$('nextBtn').textContent.replace(/\s+/g,' '));
    $('backPick').click();await sleep(50);
    console.log(' back on pick:',$('pick').classList.contains('on'),'desc:',$(mode+'D').textContent);
  }
  console.log('storage keys:',Object.keys(w.localStorage));
  console.log('errors:',errs);
  process.exit(0);
})();
