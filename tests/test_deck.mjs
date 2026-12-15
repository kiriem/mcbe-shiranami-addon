// Exercise the shipped deck code with simulated player motion. This checks the
// support layout and lifecycle, not the Bedrock native collision engine.
import {strict as assert} from "node:assert";
import {execFileSync} from "node:child_process";
import {runInNewContext} from "node:vm";
import {addonPath} from "./releases.mjs";

const examples = [
        ["asazuki",0,20.7,2.38,0,-8,2.33],["mogami",0,16,2.29,0,-8,2.29],["lcac",0,3,1.08,0,-3,1.08],
        ["osumi",1,12,3.09,0,-12,3.09],["shirase",0,19,2.83,0,-8,2.83],
    ["shiranami",0,22.4,2.36, 0,-7.5,2.64],
    ["asahi",4.96,8.25,4.44, 4,-25,4.44],
    ["hayate",0,13.44,1.76, 0,-6.5,1.68],
    ["kuroshio",0,-5.3,1.85, 0,5.1,1.88],
];
function scenario(source,box,[id,x,z,h,fx,fz,fh],yaw) {
    h=.36+(h-.36)*1.3;fh=.36+(fh-.36)*1.3;
    let riding=true,speed=0,liquid=false,valid=true,online=true,blocks=false;
    let moves=0,spawned=0,tick,vy=-.04,resets=0;
    const tiles=new Set();
    const calls=[];
    const dim={
        id:"overworld",getBlock:()=>({isLiquid:liquid}),
        getEntities:({families,location:p,maxDistance:r})=>families.includes("realship") &&
            Math.hypot(p.x-ship.location.x,p.y-ship.location.y,p.z-ship.location.z)<=r?[ship]:[],
        spawnEntity(typeId,location) {
            assert.equal(typeId,"realship:deck_support");
            for (const {location:p} of tiles)
                assert.ok(Math.abs(p.x-location.x)>=box.width || Math.abs(p.z-location.z)>=box.width,
                    "overlapping collision boxes at "+yaw);
            const tile={location,isValid:()=>tiles.has(tile),expires:time+120,
                triggerEvent(e){assert.equal(e,"realship:refresh"); tile.expires=time+120;},
                remove(){tiles.delete(tile);}};
            tiles.add(tile);
            assert.ok(tiles.size<=9);
            spawned++;
            return tile;
        }
    };
    const ship={getProperty:()=>false,dimension:dim,typeId:"realship:"+id,location:{x:112,y:63,z:-52},isValid:()=>valid,
        getVelocity:()=>({x:0,y:0,z:speed}),getRotation:()=>({x:0,y:yaw}),
        getComponent:()=>({getRiders:()=>riding?[player]:[],addRider(p){riding=p===player;return riding;}})};
    const player={id:"solo",dimension:dim,isSneaking:false,location:{...ship.location},getGameMode:()=>"survival",
        getComponent:k=>k==="minecraft:riding"&&riding?{entityRidingOn:ship}:undefined,
        tryTeleport(p,options){
            assert.equal(options.checkForBlocks,true);
            assert.equal(options.keepVelocity,false);
            if(blocks)return false;
            if(!moves) supported(p);
            player.location=p;moves++;return true;
        },
        clearVelocity(){vy=0;resets++;},
        inputInfo:{getMovementVector:()=>({x:0,y:0})},getVelocity:()=>({x:0,y:vy,z:0}),
        onScreenDisplay:{setActionBar:v=>calls.push(v)}
    };
    const world={getAllPlayers:()=>online?[player]:[]};
    let time=0;
    const system={runInterval(fn,n){assert.equal(n,1);tick=fn;},get currentTick(){return 0;}};
    const mock={world,system,console:{warn:m=>assert.fail(m)}};
    runInNewContext(source.replaceAll("export ","").replace('import { system, world } from "@minecraft/server";',''),mock);
    const run=(n=1)=>{for(let i=0;i<n;i++){
        time++;tick();
        for (const t of tiles) assert.ok(t.expires>time);
        assert.ok(tiles.size<=9);
    }};
    const pos=(u,v,y)=>{
        u*=1.3;v*=1.3;const a=yaw*Math.PI/180;
        return {x:112+u*Math.cos(a)+v*Math.sin(a),z:-52+u*Math.sin(a)-v*Math.cos(a),y:63+y};
    };
    function supported(q){
        assert.ok([...tiles].some(({location:l})=>Math.abs(l.x-q.x)<.66&&Math.abs(l.z-q.z)<.66&&
                   Math.abs(l.y+box.height-q.y)<.09),id+" support at "+JSON.stringify(q));
    }
    run();assert.equal(tiles.size,0);
    riding=false; player.isSneaking=true;vy=.42;run();
    assert.equal(vy,0);assert.equal(resets,1);
    assert.ok(Math.abs(player.location.y-63-h-.012)<.001,id+" "+player.location.y);
    assert.ok(Math.abs(player.location.z-pos(x,z,h).z)<.001);
    supported(pos(x,z,h));
    const initial=spawned;
    // A second impulse can arrive after the dismount tick.
    run();vy=.32;player.location=pos(x,z,h+.37);run();
    assert.equal(vy,0);assert.equal(resets,2);
    assert.ok(Math.abs(player.location.y-63-h)<.02);
    player.isOnGround=true;run(145);
    assert.equal(riding,false);
    assert.equal(spawned,initial);
    assert.equal(moves,2);
    // An ordinary jump later must not be intercepted.
    player.isOnGround=false;vy=.36;player.location=pos(x,z,h+.4);run();
    assert.equal(vy,.36);assert.equal(moves,2);
    vy=-.04;player.location=pos(x,z,h);run();player.isOnGround=true;
    assert.match(calls[0],/甲板/);
    player.isSneaking=false;
    for(let i=0;i<12;i++){
        player.location=pos(x,z+.12*i,h);run();supported(player.location);
    }
    player.isSneaking=true;run(20);assert.ok(riding);assert.equal(tiles.size,0);
    run();player.isOnGround=false;player.isSneaking=false;player.location=pos(0,0,1);
    speed=.85;riding=false;run();assert.equal(tiles.size,0);
    speed=0;player.location=pos(fx,fz,fh+.36);run();supported(pos(fx,fz,fh));
    player.location=pos(fx,fz,fh-.13);run();
    assert.ok(player.location.y>=63+fh);
    const corrected=moves;
    for(let i=0;i<3;i++){player.location=pos(fx,fz,fh-.13);run();}
    assert.equal(moves,corrected,"do not bounce on repeated small dips");
    player.location=pos(12,fz,fh);run();assert.equal(tiles.size,0);
    if(id==="asahi"){
        player.location=pos(4.96,40.2,h+.2);run();supported(pos(4.96,40.2,h));
        player.location=pos(4.96,41.2,h);run();assert.equal(tiles.size,0);
        player.location=pos(8.2,-25,h+.2);run();assert.equal(tiles.size,0);
        player.location=pos(8.2,-20,h+.2);run();supported(pos(8.2,-20,h));
        player.location=pos(12,0,h);run();assert.equal(tiles.size,0);
    }
    player.location=pos(x,z,h+.2);liquid=true;run();assert.equal(tiles.size,0);
    liquid=false;run();supported(pos(x,z,h));
    valid=false;run();assert.equal(tiles.size,0);
    valid=true;
    player.location=pos(x,z,h+.1);player.isOnGround=true;run();
    supported(pos(x,z,h));valid=false;run();valid=true;
    player.isFlying=true;player.isOnGround=false;player.location=pos(x,z,h+3);run();
    supported(pos(x,z,h));
    player.isFlying=false;player.location=pos(x,z,h+.05);run();supported(pos(x,z,h));
    online=false;run();assert.equal(tiles.size,0);
    online=true;player.location=pos(0,0,2);riding=true;run();riding=false;blocks=true;run();
    assert.equal(tiles.size,0);
}
for(const edition of ["Fleet","Surface"]){
    const path=addonPath(edition === "Surface");
    const pack=execFileSync("unzip",["-p",path,"Joint_BP.mcpack"]);
    const [source,box]=JSON.parse(execFileSync("python3",["-c",
        'import sys,zipfile,io,json;z=zipfile.ZipFile(io.BytesIO(sys.stdin.buffer.read()));print(json.dumps([z.read("scripts/deck.js").decode(),json.loads(z.read("entities/deck_support.json"))["minecraft:entity"]["components"]["minecraft:collision_box"]]))'
    ],{input:pack,encoding:"utf8"}));
    for (const test of examples) for (const angle of [0,45,90,135,180,270,-27]) scenario(source,box,test,angle);
    console.log(edition,"9 ships x 7 headings, dismount / late impulse / idle / jump / support spacing / walk / reboard / land / cleanup OK");
}
