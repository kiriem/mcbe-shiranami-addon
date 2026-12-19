// Exercise the script shipped in each archive with a minimal simulated Bedrock tick.
import { strict as assert } from "node:assert";
import { execFileSync } from "node:child_process";
import { runInNewContext } from "node:vm";
import {addonPath} from "./releases.mjs";

for (const edition of ["Fleet", "Surface"]) {
    const path = addonPath(edition === "Surface");
    const pack = execFileSync("unzip", ["-p", path, "Joint_BP.mcpack"]);
    const source = execFileSync("python3", ["-c",
        'import sys,zipfile,io;sys.stdout.buffer.write(zipfile.ZipFile(io.BytesIO(sys.stdin.buffer.read())).read("scripts/sailing.js"))'
    ], {input:pack, encoding:"utf8"});
    const system = {runInterval(fn,n) {assert.equal(n,1); this.tick=fn;}};
    let players = [];
    const world = {getAllPlayers: () => players};
    let guide="",axis;
    runInNewContext(source.replace(/^import .*$/gm,''),{system,world,issueHorn:()=>"",issueLights:()=>"",
        berthGuide:()=>guide,berthAxis:()=>axis});
    function rider(ship, id) {
        const messages=[];
        const player={id,messages,onScreenDisplay:{setActionBar:v=>messages.push(v)},
            getComponent:key=>key==="minecraft:riding" ? {entityRidingOn:ship} : undefined,
            inputInfo:{getMovementVector:()=>({x:0,y:player.forward})},forward:1,
            getViewDirection:()=>player.view,view:{x:.48,y:-.6,z:.64}};
        if(ship) ship.riders.push(player);
        return player;
    }
    function craft(key) {
        return {typeId:"realship:"+key,id:key,dimension:{getBlock:()=>({typeId:"minecraft:water"})},isInWater:true,location:{x:0,y:0,z:0},riders:[],
            getComponent(key) {
                assert.equal(key,"minecraft:rideable");
                return {controllingSeat:0,getRiders:()=>this.riders};
            },
            v:{x:0,y:0,z:0}, calls:0, getVelocity(){return this.v;},
            applyImpulse(impulse) {
                ++this.calls;
                for (const axis of ["x","y","z"]) this.v[axis]+=impulse[axis];
            }};
    }
    const ships=["asahi","shiranami","hayate","kuroshio","tender","sh60k","p1"].map(craft);
    const expected=[19,26,30,edition==="Fleet"?22:30,20];
    const drivers=ships.map((s,i)=>rider(s,i));
    const passenger=rider(ships[0],10);
    passenger.forward=0;
    players=[passenger,...drivers,rider(undefined,11)];
    function tick(native) {
        system.tick();
        for (const [i,s] of ships.slice(0,5).entries()) {
            const dive=i===3 && edition==="Fleet";
            if (!dive) assert.equal(s.v.y,0);
            const current=drivers[i].view;
            s.location={...s.location};
            const nativeSpeed=drivers[i].forward*native;
            const unit=dive?1:.8;
            for (const axis of ["x","y","z"]) {
                if (axis==="y"&&!dive) continue;
                s.v[axis]+=nativeSpeed*current[axis]/unit;
                s.location[axis]+=s.v[axis];
                s.v[axis]*=.8;
            }
        }
    }
    for (let i=0;i<200;i++) {
        tick(.052);
        if(i===39) assert.ok(ships[2].v.z<.5);
    }
    tick(.052);
    for (const [i,s] of ships.entries()) {
        if (i>=5) {
            assert.equal(s.calls,0);
            assert.equal(drivers[i].messages.length,0);
            continue;
        }
        assert.equal(s.calls,201);
        assert.equal(drivers[i].messages.length,21);
        assert.ok(drivers[i].messages.at(-1).includes(expected[i]+".0 ブロック/秒"));
        assert.ok(Math.abs(Math.hypot(s.v.x,s.v.y,s.v.z)*20/.8-expected[i])<.01);
    }
    assert.equal(ships[3].location.y<0,edition==="Fleet");
    for (const p of drivers) p.forward=.5;
    for(let i=0;i<80;i++)tick(.052);
    assert.match(drivers[2].messages.at(-1),/7\.5 ブロック/);
    for (const p of drivers) p.forward=0;
    for(let i=0;i<10;i++)tick(0);assert.ok(ships[2].v.z>.06);for(let i=0;i<100;i++)tick(0);
    assert.ok(ships[2].v.z<.001);
    // The alignment guide remains available at a standstill. Crossing a
    // speed sample boundary or closing the view must not corrupt the average.
    guide="北↑  東まで右 1.2°";
    const prior=drivers[2].messages.length;
    for(let i=0;i<10;i++) tick(0);
    assert.equal(drivers[2].messages.length,prior+5);
    assert.ok(drivers[2].messages.at(-1).includes(guide+"  §f0.0 b/s"));
    guide="";
    for(let i=0;i<10;i++) tick(0);
    assert.equal(drivers[2].messages.length,prior+5);
    const savedCalls=ships[2].calls;
    ships[2].isInWater=false;
    drivers[2].forward=1;
    system.tick();
    assert.equal(ships[2].calls,savedCalls);
    players=[];
    system.tick();
    assert.equal(ships[2].calls,savedCalls);
    // A stale diagonal look vector must not steer a locked hull off the pier.
    // Pitch still controls depth, and unlocking restores the original steering.
    for (const type of ["asazuki","kuroshio"]) {
        const h=craft(type),pilot=rider(h,"helm");
        players=[pilot];
        axis={x:-1,z:0};
        system.tick();
        assert.ok(h.v.x<0);
        assert.equal(h.v.z,0);
        if (type==="kuroshio" && edition==="Fleet")
            assert.ok(Math.abs(h.v.y/h.v.x-.75)<1e-9);
        else assert.equal(h.v.y,0);
        axis=undefined;
        system.tick();
        assert.ok(h.v.x>0 && h.v.z>0);
    }
    console.log(edition,"full throttle, simulated blocks/s",expected,"partial input, coast, seats and aircraft OK");
}
