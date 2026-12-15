from pathlib import Path
import json, shutil, subprocess, tempfile

s=Path('index.html').read_text().split('<script>')[-1].split('</script>')[0]
def part(a,b):return s[s.index(a):s.index(b,s.index(a))]
program = ('new Function('+json.dumps(s)+');\n(()=>{\n'+part('const V={','let rate=')+'const DB='+Path('words.json').read_text()+';\n'+'Object.assign(DB,'+Path('teaching.json').read_text()+');\n'+part('const contexts=', 'let selectedReading')+part('const sources=',"$('credits').parentElement") +part('const localClips=', 'const speakDevice=')+'''
let rate=.9,qans=null,keys=[],countable=false,quizRecorded=false;
const nodes={},document={getElementById(id){return nodes[id]||(nodes[id]={dataset:{},children:[],style:{},querySelector(){return {classList:{add(){}}}}})}},window={},toast=()=>{},spoken=[],speakDevice=t=>spoken.push(t),store=()=>null,setTimeout=()=>{},CSS={escape:s=>s};
class Audio{constructor(url){this.url=url}pause(){}play(){return Promise.resolve()}}
function check(x,msg){if(!x)throw Error(msg)}
say(soundKey("read",0));check(playing.url.endsWith("read-past.ogg"),'past');playing.onerror();check(!spoken.length,'read fallback');
say(soundKey("read",1));check(playing.url.endsWith("-read.ogg"),'present');
say("banana");playing.onerror();check(spoken[0]==="banana",'fallback');
say("ship");const prev=playing;say("sheep");prev.onerror();check(spoken.length===1,'race');
for(const [w,d] of Object.entries(DB))for(const pr of d[2])align(w,parse(pr));
'''+part('const P={', "$('pshow').onclick")+'''
let n=0,m=0,cov=0,errors=[];for(pg in P)for(pi_=0;pi_<P[pg][1].length;pi_++){
 renderCard();n++;if(!$("pshow").hidden)m++;
 if(recordings.has($('psay').dataset.say))cov++;
 const w=P[pg][1][pi_][0],opts=[...$('pguess').innerHTML.matchAll(/data-o="([^"]+)"/g)].map(m=>m[1]);
 if(opts.length<2||opts.some(o=>!V[o]))errors.push(w);
 for(const o of opts){
 renderCard();const before=gs[0];$('pguess').onclick({target:{closest:()=>({dataset:{o},classList:{add(){}}})}});
 if((gs[0]!==before)!==$('pans').innerHTML.split('本题接受 ')[1].split(' <')[0].split(' / ').includes(o))errors.push(w+o);
 }
}
const pairs=[...Object.values(V).flatMap(v=>v.cf),...Object.values(C).flatMap(c=>c[3]||[])];const unique=new Set(pairs.map(p=>p.slice().sort().join('-')));
check(n===105&&m===0&&!errors.length,'card mismatch '+errors);
check(unique.size===60&&pairs.flat().every(w=>DB[w]),'missing pair');
for(const [word,labels] of contexts)check(DB[word][2].length===labels.length,word);
const result=[Object.keys(DB).length,n,m,cov,errors,unique.size,[...unique].filter(p=>p.split('-').every(w=>recordings.has(w))).length];
const rules=w=>ruleHits(w,parse(DB[w][2][0])).map(x=>x[1]);
for(const w of ['bed','red','seed'])check(!rules(w).includes('12.3'),w);
for(const w of ['washed','played','wanted','stopped','needed'])check(rules(w).includes('12.3'),w);
check(rules('watches').includes('12.4'),'watches');
check(rules('few').filter(x=>x==='6.4').length===1,'few');
check(fdesc('o|0|#').includes('词尾'),'go');
check(ipaStr(parse(DB.needed[2][0]))==='/ˈniːdɪd/','needed');
check(ipaStr(parse(DB.watches[2][0]))==='/ˈwɑtʃɪz/','watches');
return JSON.stringify(result)})()''')
with tempfile.TemporaryDirectory() as directory:
    script = Path(directory) / 'checks.js'
    if shutil.which('node'):
        program = program.replace('(()=>{', 'console.log((()=>{', 1) + ')'
        command = ['node']
    else:
        command = ['osascript', '-l', 'JavaScript']
    script.write_text(program, encoding='utf8')
    print('Words, cards, unscored, audio cards, errors, pairs, audio pairs', flush=True)
    subprocess.run(command + [str(script)], check=True)
