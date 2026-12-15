// Run the packaged controller against a flat world with velocity drag, a wall,
// firm ground, water, and an edge. Native Bedrock touch input is not simulated.
import {strict as assert} from "node:assert";
import {execFileSync} from "node:child_process";
import {runInNewContext} from "node:vm";
import {addonPath} from "./releases.mjs";

const path=addonPath(process.argv.includes("--surface"));
const [source,defs]=JSON.parse(execFileSync("python3",["-c",`
import io, json, sys, zipfile
bp=zipfile.ZipFile(io.BytesIO(zipfile.ZipFile(sys.argv[1]).read('Joint_BP.mcpack')))
print(json.dumps([bp.read('scripts/raptor.js').decode(),{k:json.loads(bp.read('entities/'+k+'.json'))['minecraft:entity'] for k in ('f22','p1','c2','f35b','f15j','blue')}]))
`,path],{encoding:"utf8"}));
function sim(angle=0,model="f22") {
    const def=defs[model];
    const events=[],hud=[];
    let tick;
    const system={currentTick:0,runInterval(fn,n){assert.equal(n,1);tick=fn;}};
    const ground=65;
    let v={x:0,y:0,z:0},mode;
    const jet={typeId:"realship:"+model,id:"test",isValid:()=>true,getDynamicProperty:()=>undefined,setDynamicProperty(){},location:{x:0,y:ground,z:0},
        isOnGround:true,isInWater:false,dimension:{heightRange:{min:-64,max:320},
            getBlock({y,z}){return {isAir:y>=ground||!simulator.supported(z),isLiquid:jet.isInWater};}},
        getComponent:k=>{assert.equal(k,"minecraft:variant");return mode[k];},
        triggerEvent(name){
            const e=def.events[name];
            assert.ok(e);
            mode=def.component_groups[e.add.component_groups[0]];
            events.push(name);
        },
        getVelocity:()=>({...v}),applyImpulse(delta){for(const k of ["x","y","z"])v[k]+=delta[k];}
    };
    jet.triggerEvent("minecraft:entity_spawned");
    const player={id:"solo",getComponent:k=>k==="minecraft:riding"&&simulator.mounted?{entityRidingOn:jet}:undefined,
        getRotation:()=>({y:simulator.yaw}),getViewDirection:()=>({y:simulator.look}),
        inputInfo:{getMovementVector:()=>({y:simulator.power,x:0})},
        onScreenDisplay:{setActionBar:s=>hud.push(s)}};
    const world={getAllPlayers:()=>[player]};
    runInNewContext(source.replace(/^import .*$/gm,""),{launch:()=>true,deckUnder:()=>undefined,kind:e=>e.typeId.split(":")[1],system,world,console:{warn:m=>assert.fail(m)}});
    const simulator={jet,events,hud,cliff:false,wall:false,traction:1,power:0,look:0,yaw:angle,mounted:true,
        runwayStart:undefined,
        supported(z) {
            const edge=this.runwayStart;
            return !this.cliff && (edge===undefined || (z>=edge && z<edge+20));
        },
        get variant(){return mode["minecraft:variant"].value;},
        get height(){return jet.location.y-ground;},
        step(ticks=1) {
            for(let i=0;i<ticks;i++) {
                tick();
                system.currentTick++;
                const old=jet.location;
                if(this.wall)v.x=v.z=0;
                if(this.variant===0){v.x*=this.traction;v.z*=this.traction;}
                if(mode["minecraft:physics"].has_gravity)v.y-=.08;
                let y=old.y+v.y;
                jet.isOnGround=this.supported(old.z+v.z) && y<=ground;
                if(jet.isOnGround){y=ground;v.y=0;}
                jet.location={x:old.x+v.x,y,z:old.z+v.z};
                this.speed=Math.hypot(v.x,v.z)*20;
                this.distance=Math.hypot(jet.location.x,jet.location.z);
                v.x*=jet.isOnGround ? .55 : .91;v.z*=jet.isOnGround ? .55 : .91;v.y*=.98;
            }
        }
    };
    return simulator;
}
for(const yaw of [0,45,90,150,-90,180,-27]) {
    const f=sim(yaw);
    f.look=.8;f.step(60);assert.equal(f.height,0);
    f.power=1;f.step(17);
    assert.equal(f.variant,0);assert.ok(f.speed<18);
    while(!f.variant && f.distance<12) {
        const d=f.distance,s=f.speed;
        f.step();
        if(f.variant){assert.ok(s>=18 && d>=9 && d<=10);assert.ok(f.height>0);}
    }
    assert.equal(f.variant,1);
    f.look=.35;f.step(55);
    assert.equal(f.variant,2);
    f.look=0;f.step(85);assert.equal(Math.round(f.speed),48);
    f.power=-1;f.step(40);const cruise=f.speed;
    assert.ok(Math.abs(cruise-26)<.01);
    f.yaw+=90;f.power=0;f.step(50);
    assert.ok(Math.abs(f.speed-cruise)<.01);
    f.power=-1;f.step(18);f.power=0;f.look=-.45;
    assert.equal(f.variant,1);
    for(let i=0;i<300&&f.height>0;i++)f.step();
    assert.equal(f.height,0);
    f.power=1;f.look=.7;f.step(120);
    assert.equal(f.variant,0);
    assert.equal(f.speed,0);
    assert.deepEqual(f.events,["minecraft:entity_spawned","realship:lift","realship:gear_up","realship:gear_down","realship:touchdown"]);
    f.power=0;f.step();f.power=1;f.step(100);assert.ok(f.variant>0 && f.height>0);
    f.mounted=false;f.jet.triggerEvent(defs.f22.components["minecraft:rideable"].on_rider_exit_event);f.step(70);
    assert.equal(f.height,0);
}
// Physical strip spans z = -8..11. The aircraft origin is under the cockpit.
// A full-length roll from the back must lift before the far edge, even with
// an impulse-damping surface. Land on a second strip at approach speed.
for (const traction of [1,.55]) {
    const strip=sim();
    strip.runwayStart=-9;
    strip.traction=traction;
    strip.power=1;strip.look=.35;
    for(let i=0;i<30 && !strip.variant;i++)strip.step();
    assert.equal(strip.variant,1);
    assert.ok(strip.height>0 && strip.distance<11);
    const takeoff=strip.distance;
    strip.power=0;
    strip.step(30);
    strip.look=-.45;
    strip.power=-1;
    for(let i=0;i<40 && strip.speed>19;i++)strip.step();
    assert.ok(strip.speed>=18 && strip.speed<=19);
    strip.power=0;
    for(let i=0;i<150 && strip.height>.2;i++)strip.step();
    assert.ok(strip.height>0 && strip.height<=.2);
    strip.runwayStart=Math.floor(strip.jet.location.z)-7;
    strip.step(2);
    assert.ok(strip.jet.isOnGround);
    const touchdown=strip.jet.location.z;
    strip.step(30);
    const stop=strip.jet.location.z-touchdown;
    assert.ok(stop>0 && stop<9);
    assert.equal(strip.speed,0);
    assert.ok(strip.jet.isOnGround && strip.jet.location.z+2.78 < strip.runwayStart+20);
    console.log("20-block runway, traction",traction,"first airborne",takeoff.toFixed(2),"braking",stop.toFixed(2));
}
const drag=sim();
drag.traction=.55;drag.power=1;drag.look=.4;
drag.step(110);assert.ok(drag.variant>0 && drag.height>0);
const wall=sim();
wall.power=1;wall.look=1;wall.wall=true;wall.step(240);
assert.equal(wall.height,0);wall.wall=false;wall.step(3);
assert.ok(wall.speed<4);assert.equal(wall.variant,0);
const slow=sim();
slow.power=.28;slow.look=.5;slow.step(50);
assert.ok(slow.distance>9);assert.equal(slow.height,0);
const runway=sim();
runway.power=1;runway.step(125);
assert.equal(runway.variant,0);assert.ok(runway.hud.some(s=>s.includes("離陸可")));
runway.look=.8;runway.step(55);
runway.power=-1;runway.step(60);
const h=runway.height;
runway.step(10);assert.ok(runway.height<h);assert.ok(runway.hud.some(s=>s.includes("低速降下")));
const cliff=sim();
cliff.power=1;cliff.step(12);cliff.cliff=true;cliff.look=1;cliff.step(20);
assert.ok(cliff.height<0);assert.equal(cliff.variant,0);
const water=sim();
water.power=1;water.jet.isInWater=true;water.look=.7;water.step(170);
assert.equal(water.variant,0);assert.equal(water.distance,0);
for(const id of ["ch47","mh225","v22","sh60k","hayate"]) {
    const other=sim();other.jet.typeId="realship:"+id;other.power=1;other.step(120);
    assert.equal(other.distance,0);assert.equal(other.hud.length,0);
}
console.log("F-22: 7 headings, speed/distance gates, rotation, 48 -> 26 hold, auto gear, low-speed descent, landing, rearm, dismount, wall, cliff, water and other vehicles OK");

for (const [k, max, lift, run] of [["c2",32,16,10], ["p1",36,17,10], ["blue",48,18,9],
        ["f22",48,18,9], ["f35b",48,18,9], ["f15j",48,18,9]]) {
    for (const traction of [1,.55]) {
        const f=sim(0,k);
        f.traction=traction;
        f.look=.4;
        f.step(20);
        assert.equal(f.height,0);
        f.power=1;
        for(let i=0;i<80 && !f.variant;i++) {
            const d=f.distance,v=f.speed;
            f.step();
            if(f.variant) assert.ok(d>=run && v>=lift && d<12,[k,d,v]);
        }
        assert.equal(f.variant,1);
        const takeoff=f.distance;
        f.step(125);
        assert.equal(f.variant,2);
        assert.equal(f.speed,max);
        f.power=f.look=0;
        const initial=f.distance,alt=f.height;
        f.step(200);
        assert.ok(f.distance-initial>=max*9.98 && f.height>=alt-.05,k);
        const z0=f.jet.location.z;
        f.yaw=90;f.step();
        assert.ok(f.jet.location.z-z0>max/22,"turn is progressive");
        f.step(65);
        f.look=.7;
        f.power=-1;
        f.step(100);
        const high=f.height;
        f.step(20);
        assert.ok(f.speed>=7.99 && f.height<high-2 && high>5,k);
        assert.equal(f.variant,1);
        f.power=f.look=0;
        f.step(600);
        assert.equal(f.height,0);
        assert.equal(f.speed,0);
        assert.equal(f.variant,0);
        console.log(k,traction,"roll",takeoff.toFixed(2),"cruise",max,"turn/slow descent/ground stop OK");
    }
    const left=sim(0,k);
    left.look=.45;left.power=1;left.step(84);left.mounted=false;
    left.step(90);assert.equal(left.height,0,"dismount fallback "+k);
    const wall=sim(0,k);
    wall.look=.5;wall.power=1;wall.step(125);
    wall.wall=true;wall.step(12);const above=wall.height;
    wall.step(40);assert.ok(wall.height<above-3);
}
