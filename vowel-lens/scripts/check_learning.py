from pathlib import Path
import json, shutil, subprocess, tempfile
import wave

audio = Path('audio')
files = json.loads((audio / 'files.json').read_text())
levels = json.loads((audio / 'levels.json').read_text())
assert sorted(files) == sorted(levels) == sorted(p.name for p in audio.iterdir() if p.suffix in ('.ogg', '.wav'))
for name in files:
    path = audio / name
    curve = levels[name]
    assert min(curve) >= 0 and 40 < max(curve) <= 100, name
    if name.endswith('.wav'):
        with wave.open(str(path), 'rb') as wav:
            assert (wav.getframerate(), wav.getnchannels(), wav.getsampwidth()) == (24000, 1, 2)
            assert abs(len(curve) - wav.getnframes()/240) <= 1, name
            assert .18 < wav.getnframes()/24000 < 4, name
    else:
        assert path.read_bytes().startswith(b'OggS'), name


s=Path('index.html').read_text().split('<script>')[-1].split('</script>')[0]
def part(a,b):return s[s.index(a):s.index(b,s.index(a))]
program = ('new Function('+json.dumps(s)+');\n(()=>{\n'+part('const V={','let rate=')+'const DB='+Path('words.json').read_text()+';\n'+'Object.assign(DB,'+Path('teaching.json').read_text()+');\n'+part('const contexts=', 'let selectedReading')+part('const sources=',"$('credits').parentElement") +part('const aiClips=', 'const speakDevice=') + part('const ART=', 'const SK=') + part('const clamp=', 'const playArt=') + 'loadClips('+json.dumps(files)+');\n'+'''
let rate=.9,araf=0,artSym='æ',frameFn,drawn;
const cancelAnimationFrame=()=>{},requestAnimationFrame=f=>{frameFn=f;return 1};
const matchMedia=()=>({matches:false}),drawArt=x=>{drawn=x};
const nodes={},document={getElementById(id){return nodes[id]||(nodes[id]={dataset:{},children:[],style:{},querySelector(){return {classList:{add(){}}}}})}},window={},toast=()=>{},spoken=[],speakDevice=t=>spoken.push(t),store=()=>null,setTimeout=()=>{},CSS={escape:s=>s};
class Audio{constructor(url){this.url=url}pause(){}play(){return Promise.resolve()}}
function check(x,msg){if(!x)throw Error(msg)}
say(soundKey("read",0));check(playing.url.endsWith("read-past.ogg"),'past');playing.onerror();check(!spoken.length,'read fallback');
say(soundKey("read",1));check(playing.url.endsWith("-read.ogg"),'present');
say("banana");playing.onerror();if(playing)playing.onerror();check(spoken[0]==="banana",'fallback');
say("ship");const prev=playing;say("sheep");prev.onerror();check(spoken.length===1,'race');
check(sources.every(([k])=>recordings.get(k).startsWith('audio/')),'missing local source');
const sample=playing;
sample.currentTime=0;sample.duration=1;sample.onplaying();
const initial=drawn.J;
sample.currentTime=.5;frameFn();const middle=drawn.J;
sample.playbackRate=.75;frameFn();
check(middle>initial&&drawn.J===middle,'motion must follow playback, not wall time');
sample.currentTime=.99;frameFn();check(drawn.J<middle,'sound ending');
sample.onended();check(artSym==='æ','restore after playback');
let graded=false;
say('sip',.9,ok=>graded=ok,null,'ai');
check(!graded,'early scoring');
if(aiClips.has('sip')){
 check(playing.url==='audio/sip.wav','matched speaker');
 playing.onended();check(graded,'score after playback');
}
for(const [w,d] of Object.entries(DB))for(const pr of d[2])align(w,parse(pr));
'''+part('const P={', "$('pshow').onclick")+'''
let n=0,m=0,cov=0,errors=[];for(pg in P)for(pi_=0;pi_<P[pg][1].length;pi_++){
 renderCard();n++;if(!$("pshow").hidden)m++;
 if(recordings.get($('psay').dataset.say)?.startsWith('audio/'))cov++;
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
const matched=[...unique].filter(p=>pairMode(p.split('-'))!=='reference').length;
const result=[Object.keys(DB).length,n,m,cov,errors,unique.size,matched];
check(cov===105&&matched===60,'incomplete local audio '+JSON.stringify(result));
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
