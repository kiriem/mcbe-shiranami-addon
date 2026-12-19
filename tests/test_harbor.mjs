// Run the scripts and the actual Molang offsets taken from each mcaddon.
import {strict as assert} from "node:assert";
import {execFileSync} from "node:child_process";
import {runInNewContext} from "node:vm";
import {addonPath} from "./releases.mjs";

const [script,poses,keys]=JSON.parse(execFileSync("python3",["-c",`
import io, json, sys, zipfile
z=zipfile.ZipFile(sys.argv[1])
b,r=[zipfile.ZipFile(io.BytesIO(z.read('Joint_'+p+'.mcpack'))) for p in ['BP','RP']]
expr=json.loads(r.read('animations/horizon.animation.json'))['animations']['animation.realship.horizon']['bones']['horizon']['position']
keys=json.loads(r.read('render_controllers/horizon.render_controllers.json'))['render_controllers']['controller.render.realship.horizon']['arrays']['geometries']['Array.hulls']
print(json.dumps([{k:b.read('scripts/'+k+'.js').decode() for k in ('horizon','deck','lights')},expr,keys]))
`,addonPath(process.argv.includes("--surface"))],{encoding:"utf8"}));

const anchors=new Set(),ships=[],menu={},sparkles=[];
let people=[],tick,die,unloaded=false,reject=false;
const world={
    getAllPlayers:()=>people,
    afterEvents:{entityDie:{subscribe:f=>die=f}},
    beforeEvents:{worldInitialize:{subscribe:f=>f({itemComponentRegistry:{registerCustomComponent:(id,methods)=>menu[id]=methods}})}}
};
const system={currentTick:1,runInterval:(fn,step)=>{if(step===4)tick=fn;},runTimeout(){}};
const warnings=[];
const context={world,system,console:{warn:m=>warnings.push(m)}};
function run(key,extra={}){
    return runInNewContext(script[key].replace(/^import .*$/gm,"").replaceAll("export ","")+"\n"+(key==="deck"?"frame;":""),{...context,...extra});
}
run("horizon",{currentDeck:player=>player.deck});
const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y,a.z-b.z);
const p={id:"me",typeId:"minecraft:player",location:{x:0,y:72,z:0},getComponent:()=>({entityRidingOn:p.ship}),
    startItemCooldown(){},onScreenDisplay:{setActionBar(){}}};
people=[p];
function make(typeId,id,location,yaw=0){
    const prop=new Map();
    const e={id,typeId,location,dimension:dim,yaw,
        isValid:()=>!e.invalid,remove(){anchors.delete(e);e.invalid=true;},
        setRotation:r=>e.yaw=r.y,getRotation:()=>({x:0,y:e.yaw}),
        getVelocity:()=>({x:e.moving ? .4 : 0,y:0,z:0}),
        getComponent:()=>({controllingSeat:0,getRiders:()=>p.ship===e?[p]:[]}),
        setProperty:(k,v)=>prop.set(k,v),getProperty:k=>prop.get(k)??false,
        triggerEvent(k){assert.equal(k,"realship:refresh");}};
    return e;
}
const dim=p.dimension={
    id:"overworld",heightRange:{min:-64,max:320},
    getEntities:({maxDistance})=>ships.filter(h=>h.isValid() && dist(h.location,p.location)<=maxDistance),
    getBlock:()=>unloaded?undefined:{isLiquid:true},
    spawnEntity:(k,a)=>{
        assert.equal(k,"realship:horizon");
        if (reject) throw Error("unloaded");
        const view=make(k,anchors.size,a);
        anchors.add(view);return view;
    },
    spawnParticle:(k,pos,m)=>sparkles.push([k,pos,m])
};
for (const [i,key] of keys.entries()) ships.push(make(key.replace("Geometry.","realship:"),i,{x:10+i*2,y:63,z:0}));
function checkView(){
    for(const e of anchors){
        const ship=ships[e.getProperty("realship:hull")];
        assert.ok(e.getProperty("realship:ready"));
        assert.equal(ship.yaw,e.yaw);
        assert.ok(dist(e.location,p.location)<=26);
        const a=e.yaw*Math.PI/180,c=Math.cos(a),s=Math.sin(a);
        const query={body_y_rotation:e.yaw,property:key=>e.getProperty(key)};
        const math={cos:()=>c,sin:()=>s};
        const [x,y,z]=poses.map(expr=>runInNewContext(expr,{query,math})/16);
        const actual={x:e.location.x+x*c+z*s,y:e.location.y+y,z:e.location.z+x*s-z*c};
        assert.ok(dist(actual,ship.location)<.02,ship.typeId);
    }
}
const flagged=h=>h.getProperty("realship:distant");
tick();assert.equal(anchors.size,0);
for(const yaw of [0,15,45,90,179,-160,-90]) {
    p.location={x:-48,y:72,z:0};
    for(const h of ships)h.yaw=yaw;
    tick();assert.equal(anchors.size,9);assert.ok(ships.every(flagged));checkView();
    p.location={x:-115,y:91,z:13};
    tick();assert.equal(anchors.size,9);checkView();
    p.location={x:0,y:72,z:0};tick();assert.equal(anchors.size,0);assert.ok(!ships.some(flagged));
}
p.location={x:-48,y:72,z:0};reject=true;tick();
assert.equal(anchors.size,0);assert.ok(!ships.some(flagged));
reject=false;tick();assert.equal(anchors.size,9);
p.deck=ships[1];tick();assert.equal(anchors.size,8);assert.ok(!flagged(p.deck));
p.deck=undefined;
p.ship=ships[0];tick();assert.equal(anchors.size,8);assert.ok(!flagged(p.ship));
p.ship=undefined;
tick();ships[0].remove();die({deadEntity:ships[0]});assert.equal(anchors.size,8);
ships[1].remove();tick();assert.equal(anchors.size,7);
unloaded=true;
ships[2].moving=true;tick();
for(const h of ships)h.invalid=true;
p.location.x=-130;
tick();assert.equal(anchors.size,6);checkView();
p.location.x=-170;
tick();assert.equal(anchors.size,0);
unloaded=false;
for(const h of ships)h.invalid=false;
p.location.x=-46;
tick();assert.equal(anchors.size,9);
people=[p,p];tick();assert.equal(anchors.size,0);assert.ok(!ships.some(flagged));
people=[p];tick();assert.equal(anchors.size,9);
p.dimension={...dim,id:"nether",getEntities:()=>[]};
tick();assert.equal(anchors.size,0);assert.ok(!ships.some(flagged));
p.dimension=dim;
tick();assert.equal(anchors.size,9);
people=[];tick();assert.equal(anchors.size,0);
people=[p];
for(let i=0;i<5;i++) ships.push(make("realship:asazuki",20+i,{x:60+i,y:63,z:0}));
tick();assert.equal(anchors.size,12);
assert.ok(!ships.at(-1).getProperty("realship:distant"));
ships[0].location.x=999;tick();assert.ok(!flagged(ships[0]));
people=[];tick();assert.equal(anchors.size,0);assert.ok(!ships.some(flagged));
assert.equal(warnings.length,0);
console.log("9 distant models x 7 headings, actual Molang translation, return, unloaded chunk, destruction and cleanup OK");

class MolangVariableMap {setFloat(k,v){this[k]=v;}}
const frame=run("deck");
run("lights",{frame,MolangVariableMap});
for(const [i,x,y,z] of [[0,0,2.68,-7.1],[1,3.45,4.49,-21],[2,0,1.74,-6]]) {
    const h=ships[i];p.ship=h;
    for(const [j,yaw] of [0,35,90,180,-116].entries()){
        h.id="ship"+i+"-"+j;h.yaw=yaw;
        const f=frame(h);
        sparkles.length=0;
        for(const key of ["comet","flare","pulse"])menu["realship:show_"+key].onUse({source:p});
        assert.equal(sparkles.length,6);
        for(const [key,pos,vars] of sparkles){
            if(key.includes("comet")) {
                assert.ok(dist(f.world(x,y,z),pos)<1e-6);
                assert.equal(vars["variable.rs_x"],0);assert.equal(vars["variable.rs_z"],0);
            } else {
                assert.equal(vars["variable.rs_x"],-f.s);assert.equal(vars["variable.rs_z"],f.c);
            }
        }
    }
}
console.log("Three ships, five headings, matching deck origins and separate forward and vertical displays OK");
