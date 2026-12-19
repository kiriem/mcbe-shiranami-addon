import {addonPath} from "./releases.mjs";
import {execFileSync} from "node:child_process";
import {strict as assert} from "node:assert";
import {runInNewContext} from "node:vm";

const files=JSON.parse(execFileSync("python3",["-c",`
import json,sys,zipfile,io
z=zipfile.ZipFile(io.BytesIO(zipfile.ZipFile(sys.argv[1]).read('Joint_BP.mcpack')))
print(json.dumps({n.split('/')[-1]:z.read(n).decode() for n in z.namelist() if n.startswith('scripts/')}))
`, addonPath(process.argv.includes("--surface"))],{encoding:"utf8"}));
const all=[],ticks=[],menu={};
const deaths=[],props=new Map();
const world={
    getDynamicProperty:key=>props.get(key),setDynamicProperty:(key,v)=>props.set(key,v),
    getEntity:id=>all.find(e=>e.id===id && e.isValid()),getAllPlayers:()=>[p],getTimeOfDay:()=>14000,
    beforeEvents:{worldInitialize:{subscribe:fn=>fn({itemComponentRegistry:{registerCustomComponent:(k,v)=>menu[k]=v}})}},
    afterEvents:{entityDie:{subscribe:fn=>deaths.push(fn)}}
};
const system={currentTick:0,runInterval:f=>ticks.push(f),run:fn=>fn()};
let choice,buttons;
class ActionFormData {
    title(){buttons=[];return this;}
    button(label){buttons.push(label);return this;}
    body(){return this;}
    show(){const selection=buttons.indexOf(choice);return {canceled:selection<0,selection};}
}
const modules={};
function load(name) {
    const source=files[name+".js"].replace(/^import .*$/gm,"");
    const exported=[...source.matchAll(/export (?:async )?(?:const|function) (\w+)/g)].map(m=>m[1]);
    Object.assign(modules,runInNewContext(source.replaceAll("export ","")+"\n({"+exported.join(",")+"})",
        {world,system,ActionFormData,...modules,console:{warn:m=>assert.fail(m)}}));
}
for(const key of ["deck","dock","base","tender","engine","joint","raptor"])load(key);
const {frame,blueprint,build,elevator,deploy,board,visit,yard,hasCargo,attach}=modules;
assert.ok(menu["realship:terminal"]&&menu["realship:airport"]);
for(const air of [true,false]) {
    const plan=blueprint(air),pos={x:0,y:0,z:0};
    let blocked=true,fail=false;
    const cells=new Map();
    const dim={getBlock:({x,y,z})=>{
        const name=[x,y,z].join();
        return {get isAir(){return !cells.has(name)&&(!blocked||x!==plan.w-1||z!==plan.len-1);},
            get typeId(){return cells.get(name);}, setType(t){
                if (t==="minecraft:air") cells.delete(name);
                else {if (fail&&cells.size===67) throw Error("test");cells.set(name,t);}
            }};
    }};
    assert.equal(build(dim,pos,plan),false);assert.equal(cells.size,0);
    blocked=false;fail=true;
    assert.throws(()=>build(dim,pos,plan));assert.equal(cells.size,0);
    fail=false;assert.ok(build(dim,pos,plan));assert.equal(cells.size,plan.cells.length);
    assert.ok(plan.cells.every(c=>c.x>=0&&c.x<plan.w&&c.y>=0&&c.y<plan.height&&c.z>=0&&c.z<plan.len));
    console.log(air?"airport":"base",cells.size,"cells; occupied, partial rollback, open space OK");
}
const dim={id:"overworld",heightRange:{min:-64,max:320},spawnParticle(){},
    getBlock:({y})=>({isAir:y>63,isLiquid:false}),getEntities:({families,location,maxDistance})=>all.filter(e=>e.isValid()&&families.includes(e.family)&&modules.dist(e.location,location)<maxDistance),
    spawnEntity(type,pos){
        if(type==="realship:deck_support")return {triggerEvent(){},remove(){},isValid:()=>true};
        return make(type.slice(9),pos);
    }};
function make(k,location) {
    const stored=new Map(),ride={controllingSeat:0,getRiders:()=>p.mount===obj?[p]:[],addRider(pl){pl.mount=obj;return true;},ejectRiders(){if(p.mount===obj)p.mount=undefined;}};
    const obj={typeId:"realship:"+k,id:"id"+all.length,dimension:dim,location,
        family:["tender","shiranami","asazuki","asahi","osumi","lcac"].includes(k)?"realship":["hmv","tug","amphib"].includes(k)?"realship_ground":"realship_aircraft",
        v:{x:0,y:0,z:0},getVelocity(){return {...this.v};},isValid:()=>!obj.removed,remove(){this.removed=true;},setRotation(r){this.getRotation=()=>r;},
        getRotation:()=>({x:0,y:0}),getComponent:k=>k==="minecraft:rideable"?ride:k==="minecraft:variant"?{value:obj.variant??0}:undefined,
        triggerEvent(key){this.variant=key==="realship:gear_up"?2:["realship:lift","realship:gear_down"].includes(key)?1:0;},
        applyImpulse(d){for(const i of ["x","y","z"])this.v[i]+=d[i];},
        clearVelocity(){this.v={x:0,y:0,z:0};},
        teleport(q,opts){this.location={...q};if(opts?.keepVelocity===false)this.clearVelocity();if(opts?.rotation)this.getRotation=()=>opts.rotation;},tryTeleport(q){this.teleport(q);return true;},
        getDynamicProperty:key=>stored.get(key),setDynamicProperty:(key,value)=>stored.set(key,value),
        getProperty:key=>stored.get(key)??false,setProperty:(key,value)=>stored.set(key,value)};
    all.push(obj);return obj;
}
const origin={x:0,y:63,z:0},ship=make("asahi",origin);
const p={id:"me",typeId:"minecraft:player",location:frame(ship).world(4.96,4.451,8.25),dimension:dim,
    inputInfo:{getMovementVector:()=>({x:0,y:p.power})},getGameMode:()=>"creative",
    getViewDirection:()=>({x:0,y:p.look,z:1}),getRotation:()=>({x:0,y:0}),getVelocity:()=>({x:0,y:0,z:0}),
    getComponent:k=>k==="minecraft:riding"?{entityRidingOn:p.mount}:k==="minecraft:inventory"?{container:{size:0}}:undefined,
    tryTeleport(q){this.location={...q};return true;},clearVelocity(){},onScreenDisplay:{setActionBar(){}},
    getDynamicProperty:()=>true,playSound(){},power:0,look:0};
function step(n=1){
    for(let i=0;i<n;i++){
        system.currentTick++;
        for (const tick of ticks)tick();
        const m=p.mount;
        if (m) {
            m.location={...m.location};
            for(const a of ["x","y","z"]) {m.location[a]+=m.v[a];m.v[a]*=.91;}
            p.location={...m.location};
        }
    }
}
assert.ok(visit(p,ship));
elevator(p,ship);step(41);assert.equal(ship.getProperty("realship:lowered"),true);
deploy(p,ship);const plane=world.getEntity(hasCargo(ship));
assert.equal(plane.typeId,"realship:f35b");assert.ok(Math.abs(plane.location.y-64.39)<.003);
elevator(p,ship);step(20);assert.ok(Math.abs(plane.location.y-66.535)<.003);
step(21);assert.ok(Math.abs(plane.location.y-68.68)<.003);
board(p,ship);assert.equal(p.mount,plane);step(4);assert.ok(!hasCargo(ship));
p.power=1;p.look=.32;step(17);assert.equal(plane.variant,0);
step(7);assert.equal(plane.variant,1);assert.ok(plane.location.y>69.1);
p.power=0;p.look=0;step(42);
plane.setDynamicProperty("realship:vertical",true);
step(32);assert.ok(Math.abs(plane.v.z)<.001);
assert.ok(plane.location.z>39.8); // Aircraft has already crossed the bow. Simulate return over the landing mark.
plane.location={...frame(ship).world(3.75,10,22)};p.location={...plane.location};
step(105);assert.equal(plane.variant,0);assert.ok(Math.abs(plane.location.y-68.684)<.012);
p.mount=undefined;step(3);assert.equal(hasCargo(ship),plane.id);
console.log("Izumo deck, hangar, lift, takeoff gate, vertical descent, touchdown and recovery OK");
for(const [i,k] of ["c2","lcac","osumi","tug"].entries()) {
    const h=make(k,{x:100+i*100,y:64,z:0}),v=make(k==="tug"?"f15j":"hmv",{...h.location,z:4});
    if(k!=="tug"){yard(p,h);assert.ok(!hasCargo(h));h.setProperty("realship:open",true);}
    yard(p,h);assert.equal(hasCargo(h),v.id);
    if(k==="c2") {
        assert.ok(Math.abs(v.location.y-h.location.y-.59*1.15-.016)<.001);
        assert.ok(Math.abs(v.location.z-h.location.z+4.12*1.15)<.001);
    }
    if(k==="tug") assert.ok(h.location.z-v.location.z>2.175+2.383);
    assert.equal(attach(h,plane),false);h.location.x+=6;step(5);assert.ok(Math.abs(v.location.x-h.location.x-(k==="osumi"?1.053:0))<.001);
    yard(p,h);assert.ok(!hasCargo(h));assert.ok(!v.getDynamicProperty("realship:carrier"));
}
console.log("Four transport hosts; closed ramp, duplicate prevention, transit and unload OK");
// Check the human-scale corridor inside a scaled vessel at oblique headings.
const atago=make("shiranami",{x:-80,y:63,z:40});
atago.family="realship";
p.mount=undefined;
p.setRotation=r=>p.facing=r;
let support=new Set();
const spawn=dim.spawnEntity;
dim.spawnEntity=(type,pos)=>{
    if(type!=="realship:deck_support")return spawn(type,pos);
    const tile={pos,triggerEvent(){},remove(){support.delete(tile);},isValid:()=>support.has(tile)};
    support.add(tile);return tile;
};
for(const yaw of [0,30,45,83,95,180,271]) {
    atago.getRotation=()=>({x:0,y:yaw});
    const f=frame(atago);
    p.location=f.world(0,2.36,22.4);
    assert.ok(visit(p,atago,"cic"));
    assert.equal(p.facing.y,yaw);
    assert.ok(Math.abs(p.location.y-64.464)<.001);
    assert.ok(Math.abs(f.local(p.location).z*1.3-22.886)<.001);
    for(let j=0;j<=31;j++){
        p.location=f.world(0,1.2,16.21+(1.81-j*.1)/1.3);
        step(1);
        assert.ok([...support].some(t=>Math.abs(t.pos.x-p.location.x)<.6 && Math.abs(t.pos.z-p.location.z)<.6 &&
            Math.abs(t.pos.y+.1-p.location.y)<.02));
        assert.ok(support.size<=9);
    }
    assert.ok(visit(p,atago,"deck"));
    assert.ok(Math.abs(p.location.y-65.972)<.001);
}
atago.v.x=1;
assert.equal(visit(p,atago,"cic"),false);
step(1); assert.equal(support.size,0);
console.log("Atago CIC floor, aisle, exit, moving interlock and support cleanup on 7 headings OK");

const coast=make("asazuki",{x:280,y:63,z:300});
atago.v.x=0;
const {deckUnder,currentDeck,dist}=modules;
let lastHud="";
p.onScreenDisplay.setActionBar=t=>lastHud=t;
for (const [h,k,level,z] of [[coast,"mh225",2.38,21.45],[atago,"sh60k",2.36,23.5],
    [atago,"mh225",2.36,23.5],[atago,"v22",2.36,21.92],[atago,"ch47",2.36,21.92]]) {
    const heli=make(k,{...h.location});
    assert.equal(frame(heli).sy,1.35);
    for (const yaw of [0,45,117,180,271]) {
        h.getRotation=()=>({x:0,y:yaw});
        const f=frame(h);
        heli.location=f.world(0,level,14);
        assert.equal(deckUnder(heli),undefined);
        heli.location=f.world(2.2,level,z);
        assert.equal(deckUnder(heli),undefined);
        heli.location=f.world(0,level,z);
        h.v.x=.1;
        assert.equal(deckUnder(heli),undefined);
        h.v.x=0;
        const fixed=make("f35b",{...heli.location});
        assert.equal(deckUnder(fixed),undefined);
        assert.equal(attach(h,fixed),false);
        if (h===coast) assert.equal(deckUnder(make("ch47",{...heli.location})),undefined);
        // A fast fly-by must never be captured.
        p.mount=heli;
        heli.v={x:.52,y:0,z:0};
        step();
        assert.ok(lastHud.includes("減速"));
        p.mount=undefined;step();
        assert.ok(!hasCargo(h));
        p.mount=heli;
        heli.location=f.world(.72,level+.87,z+1.3);
        heli.v={x:0,y:0,z:0};
        for(let i=0;i<28;i++){heli.v.y=-.42;step();}
        assert.ok(lastHud.includes("降りると固定"));
        assert.ok(Math.abs(deckUnder(heli).gap)<.002);
        assert.ok(!hasCargo(h));
        p.mount=undefined;step(3);
        assert.equal(hasCargo(h),heli.id);
        assert.equal(currentDeck(p),h);
        assert.ok(Math.abs(f.local(p.location).x-1.52)<.01);
        const target=f.world(0,level,z);target.y+=.016;
        assert.ok(dist(heli.location,target)<.001);
        assert.equal(heli.getRotation().y,yaw);
        assert.ok(!deckUnder(make(k,{...target})));
        assert.ok(!attach(h,make(k,{...target})));
        // The parked helicopter follows once the ship gets under way.
        h.location={...h.location,x:h.location.x+2};h.v.x=.4;step();
        assert.equal(currentDeck(p),undefined);
        assert.ok(Math.abs(heli.location.x-target.x-2)<.001);
        board(p,h);assert.equal(p.mount,undefined);
        h.v.x=0;
        assert.ok(visit(p,h));
        board(p,h);assert.equal(p.mount,heli);
        heli.v.y=.42;step(4);
        assert.ok(!hasCargo(h));
        assert.ok(!heli.getDynamicProperty("realship:carrier"));
        assert.ok(heli.location.y>target.y+1);
        p.mount=undefined;step();
        assert.ok(!hasCargo(h));
    }
    console.log(h.typeId,k,"5 headings, approach, parking, transit and departure OK");
}
p.location=frame(coast).world(0,2.38,20.7);
assert.ok(visit(p,coast));
const inventory={size:1,getItem(){return this.item;},setItem(i,v){this.item=v;}};
const component=p.getComponent;
p.getComponent=k=>k==="minecraft:inventory"?{container:inventory}:component(k);
p.getGameMode=()=>"survival";
deploy(p,coast);assert.ok(!hasCargo(coast));
inventory.item={typeId:"realship:mh225_kit"};
deploy(p,coast);assert.ok(!inventory.item);
const parked=world.getEntity(hasCargo(coast));
assert.equal(parked.typeId,"realship:mh225");
assert.ok(Math.abs(frame(coast).local(p.location).x-1.52)<.01);
p.getGameMode=()=>"creative";
deploy(p,coast);assert.equal(hasCargo(coast),parked.id);
board(p,coast);step(2);assert.equal(p.mount,parked);assert.ok(!hasCargo(coast));
console.log("Asazuki MH225 kit deployment, inventory and duplicate checks OK");

// Exercise the actual terminal callback, including UI selection and guards.
async function select(label) {
    choice=label;
    menu["realship:terminal"].onUse({source:p});
    await new Promise(resolve=>setImmediate(resolve));
    assert.ok(buttons.includes(label),label+" missing in "+buttons.join(", "));
    assert.ok(!buttons.some(name=>name.includes("車両を")));
}
p.mount=undefined;step(3);
assert.equal(hasCargo(coast),parked.id);
await select("後部甲板のヘリに搭乗");
assert.equal(p.mount,parked);
parked.v.y=.42;step(8);
p.mount=undefined;step();
assert.ok(!hasCargo(coast));
assert.ok(visit(p,coast));
await select("後部甲板に MH225 を配置");
assert.equal(world.getEntity(hasCargo(coast)).typeId,"realship:mh225");
assert.notEqual(hasCargo(coast),parked.id);
console.log("Terminal menu deployment and boarding OK");

// Real terminal callbacks. A tender must not take over an occupied aircraft bay.
for (const h of [atago,ship]) {
    p.mount=undefined;
    h.isInWater=true;
    h.getRotation=()=>({x:0,y:37});
    const f=frame(h);
    const aircraft=h===atago?make("sh60k",{...h.location}):plane;
    if (!hasCargo(h)) assert.ok(attach(h,aircraft));
    assert.equal(hasCargo(h),aircraft.id);
    p.location=f.world(0,2.36,22.4);
    assert.ok(visit(p,h));
    const lower="搭載艇を降ろして乗る",back="搭載艇を回収して母艦へ";
    let obstacle="both";
    const blocks=dim.getBlock;
    dim.getBlock=({x,y,z})=>{
        const side=f.local({x,z}).x;
        if (y<63) return {typeId:"minecraft:water",isLiquid:true};
        return {isAir:!(y===64&&(obstacle==="both"||obstacle==="one"&&side>4))};
    };
    await select(lower);
    assert.ok(!p.mount && !h.getDynamicProperty("realship:tender_id"));
    obstacle="one";
    await select(lower);
    const c=p.mount;
    assert.equal(c.typeId,"realship:tender");
    assert.equal(c.getRotation().y,37);
    assert.ok(f.local(c.location).x<0);
    assert.ok(h.getProperty("realship:tender_out"));
    assert.equal(c.getDynamicProperty("realship:home_id"),h.id);
    assert.equal(h.getDynamicProperty("realship:tender_id"),c.id);
    step(2);
    const initial={...c.location};
    c.location.x+=48;step();
    await select(back);
    assert.equal(p.mount,c);assert.ok(c.isValid());
    c.location=initial;step();
    h.v.x=.2;
    await select(back);
    assert.equal(p.mount,c);
    h.v.x=0;
    await select(back);
    assert.equal(p.mount,undefined);
    assert.equal(currentDeck(p),h);
    assert.ok(!c.isValid() && !h.getProperty("realship:tender_out"));
    assert.equal(hasCargo(h),aircraft.id);
    obstacle="none";
    await select(lower);step();
    const c2=p.mount;
    assert.ok(f.local(c2.location).x>0);
    c2.v.x=.46;
    p.mount=undefined;step(3);
    assert.equal(currentDeck(p),c2);
    assert.equal(c2.v.x,0);
    assert.ok(Math.abs(p.location.y-c2.location.y-.722)<.002);
    assert.ok(visit(p,h));
    await select("搭載艇を回収");
    assert.ok(!buttons.includes(lower) && !c2.isValid());
    await select(lower);
    const c3=p.mount;
    p.mount=undefined;
    h.unloaded=true;
    const lookup=world.getEntity;
    world.getEntity=id=>id===h.id?undefined:lookup(id);
    for(const cb of deaths)cb({deadEntity:c3});
    c3.remove();
    world.getEntity=lookup;
    assert.ok(visit(p,h));
    await select(lower);
    assert.equal(p.mount.typeId,"realship:tender");
    step();
    await select(back);
    assert.equal(currentDeck(p),h);
    assert.equal(hasCargo(h),aircraft.id);
    dim.getBlock=blocks;
    console.log(h.typeId,"tender deployment, blocked shore, distance, ship motion, return, deck recovery, lost boat and aircraft isolation OK");
}

// Run the shipped controller through repeated surface-water transitions, with
// native horizontal thrust and drag. The camera may pitch up at the surface.
{
    let tick;
    const sub=make("kuroshio",{x:0,y:62.65,z:0});
    const rider={id:"test",onScreenDisplay:{setActionBar(){}},
        getComponent:()=>({entityRidingOn:sub}),inputInfo:{getMovementVector:()=>({x:0,y:power})},
        getViewDirection:()=>({x:0,y:.6,z:.8})};
    let power=1;
    sub.dimension={getBlock:q=>({typeId:q.y<63?"minecraft:water":"minecraft:air"})};
    sub.getComponent=()=>({controllingSeat:0,getRiders:()=>[rider]});
    runInNewContext(files["sailing.js"].replace(/^import .*$/gm,""),{
        system:{runInterval:fn=>tick=fn,currentTick:0},world:{getAllPlayers:()=>[rider]},
        issueLights:()=>"",issueHorn:()=>"",berthGuide:modules.berthGuide,berthAxis:modules.berthAxis,console:{warn:t=>assert.fail(t)}
    });
    const speeds=[];
    function run(n) {
        for(let j=0;j<n;j++) {
            sub.isInWater=j%4!==3;
            tick();
            assert.equal(sub.v.y,0);
            sub.v.z+=power*.048;
            speeds.push(sub.v.z*20);
            sub.location={...sub.location,z:sub.location.z+sub.v.z};
            sub.v.z*=.8;
        }
    }
    run(180);assert.ok(Math.abs(speeds.at(-1)-30)<.05);
    assert.ok(speeds[40]<speeds[100] && speeds[100]<speeds[179]);
    power=0;run(40);
    assert.ok(speeds.at(-1)>17 && speeds.at(-1)<19);
    run(65);assert.ok(Math.abs(speeds.at(-1))<.01);
    power=1;run(180);power=-1;run(24);assert.ok(speeds.at(-1)<=0);
    console.log("Surfaced submarine: 30 b/s despite waterline crossings, five-second coast and reverse braking OK");
}

// Real session transitions must retire old engine handles before the new family starts.
{
    const live=new Set();
    let muted=false;
    p.getDynamicProperty=k=>k==="realship:quiet"?muted:true;
    p.playSound=id=>live.add(id);
    p.runCommand=cmd=>{
        assert.ok(cmd.startsWith("stopsound @s realship."));
        assert.ok(live.delete(cmd.split(" ").at(-1)),cmd);
    };
    const mount=(name,v)=>{
        const e=make(name,{x:2025,y:65,z:2010});
        e.v.z=v;
        p.mount=e;
        step();
    };
    mount("asazuki",1.2);
    assert.deepEqual([...live],["realship.marine_start","realship.marine_fast"]);
    mount("mh225",.5);
    assert.deepEqual([...live],["realship.rotor_start","realship.rotor_fast"]);
    muted=true;step();
    assert.equal(live.size,0);
    muted=false;step();
    assert.equal(live.size,2);
    mount("hmv",0);
    assert.deepEqual([...live],["realship.road_start"]);
    p.mount=undefined;step();
    assert.equal(live.size,0);
    console.log("Vehicle switch, mute, resume and dismount retire only the rider's motor sounds OK");
}

// Exercise the actual touch menu, north-up overhead camera and return
// from interiors. A cancelled or stale form must never take over another ship.
{
    const up="視点切替  /  上から見る",back="視点切替  /  通常視点に戻す",bridge="艦橋に戻る";
    const align="船首のずれを0°にする",unlock="船首の固定を解除";
    p.getRotation=()=>({...p.facing});
    let camera,clears=0,paused;
    p.camera={
        clear(){camera=undefined;clears++;},
        setCamera(id,pose){assert.equal(id,"minecraft:free");camera=pose;}
    };
    const originalShow=ActionFormData.prototype.show;
    async function choose(label) {
        choice=label;
        menu["realship:terminal"].onUse({source:p});
        await new Promise(resolve=>setImmediate(resolve));
        assert.ok(buttons.includes(label),label+" missing in "+buttons.join(", "));
    }
    const cases=[
        ["shiranami",-21.59,38.37],["asahi",-34.45,53.84],["hayate",-12.27,22.6],
        ["kuroshio",-13.59,20.33],["asazuki",-17.5,35.93],["shirase",-15.68,32.2],
        ["mogami",-16.97,28.3],["osumi",-23.47,42.6],["lcac",-7.07,7.89],
        ["tender",-2.1,2.2]
    ];
    const hulls=[];
    const headings=[
        [-180,"北向き  0.0°"],[-178,"北まで左 2.0°"],[-135.1,"北まで左 44.9°"],
        [-134.9,"東まで右 44.9°"],[-91.2,"東まで右 1.2°"],[-90,"東向き  0.0°"],
        [-89.8,"東まで左 0.2°"],[-.1,"南まで右 0.1°"],[0,"南向き  0.0°"],
        [44.9,"南まで左 44.9°"],[45.1,"西まで右 44.9°"],[90,"西向き  0.0°"],
        [179.9,"北まで右 0.1°"],[180,"北向き  0.0°"],
        [-135,"東まで右 45.0°"],[-45,"南まで右 45.0°"],[45,"西まで右 45.0°"],[135,"北まで右 45.0°"]
    ];
    for(const [i,[k,bow,stern]] of cases.entries()) {
        const h=make(k,{x:3000+200*i,y:63,z:-510});
        hulls.push(h);
        h.family="realship";
        h.setRotation({x:0,y:37});
        p.location={...h.location};
        assert.ok(visit(p,h));
        if (k!=="tender") {
            if(k==="shiranami") await choose("艦内見学  /  CIC");
            if(k==="asahi") await choose("格納庫へ");
            if(k==="kuroshio") await choose("艦内見学  /  操縦室");
            assert.equal(currentDeck(p),h);
            await choose(bridge);
            assert.equal(p.mount,h);
            assert.equal(currentDeck(p),undefined);
            assert.equal(support.size,0);
            assert.equal(p.facing.y,37);
            assert.equal(p.facing.x,0);
        } else p.mount=h;
        step();
        await choose(up);
        assert.ok(!buttons.includes(align));
        h.v.x=.22;
        for(const [yaw,label] of headings) {
            h.setRotation({x:0,y:yaw});
            h.location={...h.location,z:h.location.z+.91};
            h.v.x=.22;
            const f=frame(h);
            step();
            assert.equal(camera.rotation.y,180);
            assert.equal(camera.rotation.x,90);
            assert.equal(h.getRotation().y,yaw);
            const guide=modules.berthGuide(p,h);
            assert.ok(guide.includes("北↑") && guide.includes(label),guide);
            assert.equal(guide.includes("§a"),yaw%90===0);
            assert.equal(modules.berthGuide(p,{id:"other"}),"");
            const center=f.local(camera.location);
            assert.ok(Math.abs(center.x-(k==="asahi"?3.45:0))<.001,k);
            const range=(camera.location.y-63-5)*Math.tan(27.5*Math.PI/180);
            for(const end of [bow,stern]) assert.ok(Math.abs(end-center.z*f.sz)<range,k);
            assert.equal(p.mount,h);
            assert.equal(h.v.x,.22*.91);
            const target={"北":-180,"東":-90,"南":0,"西":90}[label[0]];
            const before={...h.location};
            const angle=yaw*Math.PI/180;
            const motion=yaw===0?0:yaw<0?-.12:.12;
            h.v={x:-Math.sin(angle)*motion,y:.015,z:Math.cos(angle)*motion};
            await choose(align);
            assert.ok((h.getRotation().y-target)%360===0);
            assert.ok((p.facing.y-target)%360===0);
            assert.equal(modules.berthAxis(p,h).yaw,target);
            assert.equal(modules.berthAxis(p,{id:"other"}),undefined);
            assert.equal(p.mount,h);
            assert.deepEqual(h.location,before);
            assert.ok(Math.abs(h.v.x+Math.sin(target*Math.PI/180)*motion)<1e-9);
            assert.ok(Math.abs(h.v.z-Math.cos(target*Math.PI/180)*motion)<1e-9);
            assert.equal(h.v.y,.015);
            assert.ok(modules.berthGuide(p,h).includes("§a"+label[0]+"向き  0.0°"));
            h.clearVelocity();
            // A late rider update can rotate the hull again after the form closes.
            // Reproduce both a small kick and repeated sub-display-resolution drift.
            const still={...h.location};
            for(const error of [.43,-.19,.003]) {
                const yaw=target+error;
                h.setRotation({x:3,y:yaw< -180?yaw+360:yaw});
                p.setRotation({x:-17,y:target-error});
                step();
                assert.equal(h.getRotation().y,target,k+" drifted after alignment");
                assert.equal(p.facing.y,target);
                assert.equal(h.getRotation().x,3);
                assert.equal(p.facing.x,-17);
                assert.deepEqual(h.location,still);
                assert.equal(camera.rotation.y,180);
                assert.deepEqual(camera.location,modules.berthView(h).location);
            }
            assert.ok(modules.berthGuide(p,h).includes("固定中"));
            await choose(unlock);
            assert.ok(!buttons.includes(align));
            assert.ok(!modules.berthGuide(p,h).includes("固定中"));
            assert.equal(modules.berthAxis(p,h),undefined);
        }
        h.v.x=0;
        if (k==="kuroshio") assert.equal(modules.berthGuide(p,h).includes("深度"),!process.argv.includes("--surface"));
        await choose(back);assert.equal(camera,undefined);
        assert.equal(modules.berthGuide(p,h),"");
        await choose(up);step();
        if (k==="kuroshio") {
            if (process.argv.includes("--surface")) assert.ok(!buttons.some(b=>b.includes("潜望鏡")));
            else {
                await choose(align);
                await choose("潜望鏡  /  海面を見る");step(2);
                assert.equal(camera.rotation.x,0);
                assert.equal(modules.berthGuide(p,h),"");
                assert.equal(modules.berthAxis(p,h),undefined);
                await choose(up);step();assert.equal(camera.rotation.x,90);
                assert.equal(camera.rotation.y,180);
            }
        }
        if (k!=="tender") {
            await choose(align);
            await choose(bridge);
            assert.equal(camera,undefined);
            assert.equal(modules.berthAxis(p,h),undefined);
            assert.equal(p.mount,h);
            await choose(up);step();
        }
        assert.ok(camera);
        await choose(align);
        p.mount=undefined;step(4);
        assert.equal(camera,undefined);
        assert.equal(modules.berthAxis(p,h),undefined);
        assert.equal(currentDeck(p),h);
        p.location={x:0,y:75,z:1200};step();
    }
    assert.equal(clears,process.argv.includes("--surface")?29:31);
    const h=hulls[0];
    p.location={...h.location};
    assert.ok(visit(p,h,"cic"));
    const ride=h.getComponent("minecraft:rideable");
    const add=ride.addRider;
    ride.addRider=()=>false;
    await choose(bridge);
    assert.equal(currentDeck(p),h);assert.ok(support.size>0);
    ride.addRider=add;
    h.v.z=.5;
    await choose(bridge);assert.ok(!p.mount);h.v.z=0;
    await choose(bridge);step();assert.equal(p.mount,h);
    await choose(up);step();
    // An open form is not permission to steer from another seat or after
    // dismount. A live lock must also end on loss of the helm.
    h.setRotation({x:0,y:16});
    ActionFormData.prototype.show=function(){
        const selection=buttons.indexOf(align);
        return new Promise(resolve=>{paused=()=>resolve({selection});});
    };
    menu["realship:terminal"].onUse({source:p});
    assert.ok(buttons.includes(align));
    ride.controllingSeat=1;
    paused();await new Promise(resolve=>setImmediate(resolve));
    assert.equal(h.getRotation().y,16);
    ActionFormData.prototype.show=originalShow;
    choice=align;
    menu["realship:terminal"].onUse({source:p});
    await new Promise(resolve=>setImmediate(resolve));
    assert.ok(!buttons.includes(align));
    ride.controllingSeat=0;
    await choose(align);step();
    assert.equal(h.getRotation().y,0);
    const steady=h.getRotation(),look=p.facing;
    step(120);
    assert.equal(h.getRotation(),steady);
    assert.equal(p.facing,look);
    h.setRotation({x:0,y:-.27});
    step();
    assert.equal(h.getRotation().y,0);
    ride.controllingSeat=1;
    h.setRotation({x:0,y:12});step(3);
    assert.equal(h.getRotation().y,12);
    ride.controllingSeat=0;
    step();assert.equal(h.getRotation().y,12);
    await choose(align);
    assert.equal(h.getRotation().y,0);
    await choose(back);
    h.setRotation({x:0,y:22});step();
    assert.equal(h.getRotation().y,22);
    await choose(up);step();
    assert.equal(h.getRotation().y,22);
    await choose(align);
    p.mount=hulls[1];step();assert.equal(camera,undefined);
    assert.equal(modules.berthAxis(p,h),undefined);
    ActionFormData.prototype.show=function(){
        const selection=buttons.indexOf(up);
        return new Promise(resolve=>{paused=()=>resolve({selection});});
    };
    menu["realship:terminal"].onUse({source:p});
    p.mount=undefined;step();
    paused();await new Promise(resolve=>setImmediate(resolve));
    step();assert.equal(camera,undefined);
    ActionFormData.prototype.show=originalShow;
    console.log("Bridge, interiors, 10 north-up views x "+headings.length+" headings, yaw drift, lock, release, scope, stale form and dismount OK");
}
