// Run the archived motor scheduler against a moving listener and irregular ticks.
import {strict as assert} from "node:assert";
import {execFileSync} from "node:child_process";
import {runInNewContext} from "node:vm";
import {addonPath} from "./releases.mjs";

const [source,defs]=JSON.parse(execFileSync("python3",["-c",`
import io,json,sys,zipfile
outer=zipfile.ZipFile(sys.argv[1])
bp,rp=[zipfile.ZipFile(io.BytesIO(outer.read('Joint_'+x+'.mcpack'))) for x in ('BP','RP')]
print(json.dumps([bp.read('scripts/engine.js').decode(),json.loads(rp.read('sounds/sound_definitions.json'))['sound_definitions']]))
`,addonPath(process.argv.includes("--surface"))],{encoding:"utf8"}));

const {engine,silence}=runInNewContext(source.replaceAll("export ","")+"\n({engine,silence})",
    {console:{warn:s=>assert.fail(s)}});
for (const family of ["air","marine","road","rotor"]) {
    const session={},sounds=[],active=new Map();
    let now=0,quiet=false;
    const p={location:{x:0,y:0,z:0},getDynamicProperty:k=>k==="realship:quiet"&&quiet,
        playSound(id,opts){
            assert.equal(opts.location,undefined);
            assert.equal(defs[id].category,"ui");
            assert.equal(defs[id].sounds[0].is3D,false);
            assert.equal(defs[id].sounds[0].stream,false);
            sounds.push({id,now});active.set(id,now+(id.endsWith("_fast")?5500:9500));
        },
        runCommand(cmd){
            const [key,to,id]=cmd.split(" ");
            assert.equal(key,"stopsound");
            assert.equal(to,"@s");
            assert.ok(id.startsWith("realship."+family+"_"));
            active.delete(id);
        }};
    for(let i=0;now<72000;i++) {
        p.location.z=now*.048;
        for (const [id,end] of active) if (now>=end) active.delete(id);
        engine(p,session,family,i===0?0:48,now);
        now+=i%147===72?975:[55,50,51,65][i%4];
    }
    const beds=sounds.filter(s=>!s.id.endsWith("_fast"));
    assert.equal(beds.length,9);
    for(let i=1;i<beds.length;i++) {
        assert.ok(beds[i].now-beds[i-1].now<9500);
        assert.ok(beds[i].now-i*8000<1000);
    }
    const before=sounds.length;
    for(const v of [5,4,3,5.15,3.31]) engine(p,session,family,v,now);
    assert.ok(sounds.length-before<=2);
    engine(p,session,family,0,now);
    assert.ok(!active.has("realship."+family+"_fast"));
    assert.ok(active.has("realship."+family+"_idle"));
    quiet=true;engine(p,session,family,15,now);
    assert.equal(active.size,0);
    quiet=false;engine(p,session,family,15,now+500);
    assert.equal(active.size,2);
    silence(p,session);assert.equal(active.size,0);
    engine(p,session,family,15,now+510);
    assert.ok(sounds.at(-2).id.endsWith("_start"));
    const len=sounds.length;
    now+=51000;
    for (const [id,end] of active) if (now>=end) active.delete(id);
    engine(p,session,family,15,now);
    assert.equal(sounds.length-len,2);
    silence(p,session);
    assert.equal(active.size,0);
}
console.log("Motor beds: 72 s irregular clock, hysteresis, >3 km of travel, mute, resume, long stall and exit OK");
