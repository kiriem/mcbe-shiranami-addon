// Single player. Keep a lightweight, non-colliding view of a distant hull.
// Real ships stay in place. Never force a chunk to load.
import { system, world } from "@minecraft/server";
import { currentDeck } from "./deck.js";

const types=__SHIP_IDS__;
const FAR="realship:distant",START=44,END=160,MAX=12;
const records=new Map();
const distance=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y,a.z-b.z);

function remove(view) {
    try { if (view?.isValid()) view.remove(); } catch { /* Also transient and timed. */ }
}
function useDistantModel(ship,far) {
    if (ship?.isValid() && ship.getProperty(FAR)!==far) ship.setProperty(FAR,far);
}
function close(record) {
    remove(record.view);
    record.view=undefined;
    useDistantModel(record.ship,false);
}
function clear() {
    for (const rec of records.values()) close(rec);
    records.clear();
}
function loaded(dim,pos) {
    try { return !!dim.getBlock(pos); } catch { return false; }
}
function show(rec,player) {
    const pos=player.location,dim=player.dimension;
    let view=rec.view;
    if (!view?.isValid() || distance(view.location,pos)>26) {
        // Re-anchor only after travelling some distance. Teleporting an anchor
        // on every tick would interpolate its position and make the model jump.
        const a={...pos,y:Math.min(dim.heightRange.max-1,pos.y+5)};
        const next=dim.spawnEntity("realship:horizon",a);
        remove(view);
        rec.view=view=next;
        view.setProperty("realship:hull",rec.type);
        rec.yawSent=undefined;
        rec.sent={};
    }
    if (rec.yaw!==rec.yawSent) {
        view.setRotation({x:0,y:rec.yaw});
        rec.yawSent=rec.yaw;
    }
    const anchor=view.location;
    for (const axis of ["x","y","z"]) {
        const d=rec.pos[axis]-anchor[axis];
        if (rec.sent[axis]===undefined || Math.abs(rec.sent[axis]-d)>.01) {
            view.setProperty("realship:d"+axis,d);
            rec.sent[axis]=d;
        }
    }
    if (!view.getProperty("realship:ready")) view.setProperty("realship:ready",true);
    view.triggerEvent("realship:refresh");
    useDistantModel(rec.ship,true);
}
function update(player) {
    const dim=player.dimension,pos=player.location;
    const deck=currentDeck(player);
    const ships=dim.getEntities({families:["realship"],location:pos,maxDistance:END+14});
    const seen=new Set();
    for (const ship of ships) {
        const type=types.indexOf(ship.typeId);
        if (type<0 || !ship.isValid()) continue;
        seen.add(ship.id);
        let rec=records.get(ship.id);
        if (!rec || rec.dimension!==dim.id) {
            if (rec) close(rec);
            rec={type,dimension:dim.id};
            records.set(ship.id,rec);
        }
        rec.ship=ship;
        rec.pos=ship.location;
        rec.yaw=ship.getRotation().y;
        const v=ship.getVelocity();
        rec.occupied=ship.getComponent("minecraft:rideable").getRiders().length>0;
        rec.moored=!rec.occupied && Math.hypot(v.x,v.z)<.045;
    }
    const candidates=[];
    for (const [id,rec] of records) {
        const d=distance(rec.pos,pos);
        // Only remember stationary ships in unloaded chunks while they are
        // still in sight. A removed ship in a loaded chunk is never retained.
        if (rec.dimension!==dim.id || d>END+12 ||
            (!seen.has(id) && (rec.ship.isValid() || !rec.moored || loaded(dim,rec.pos)))) {
            close(rec);
            records.delete(id);
            continue;
        }
        // A walker on Izumo's stern can be 53 blocks from the bridge.
        if (deck?.id===id || rec.occupied || d<(rec.view?START-4:START) || d>END) close(rec);
        else candidates.push([d,rec]);
    }
    candidates.sort((a,b)=>a[0]-b[0]);
    for (const [i,[,rec]] of candidates.entries()) {
        if (i>=MAX) {close(rec);continue;}
        try { show(rec,player); }
        catch (err) {
            close(rec);
            if (system.currentTick%200===0) console.warn("Shiranami horizon: "+err);
        }
    }
}
world.afterEvents.entityDie.subscribe(({deadEntity})=>{
    const rec=records.get(deadEntity.id);
    if (rec) {remove(rec.view);records.delete(deadEntity.id);}
});
system.runInterval(()=>{
    const players=world.getAllPlayers();
    if (players.length!==1) return clear();
    try { update(players[0]); }
    catch (err) {
        clear();
        if (system.currentTick%200===0) console.warn("Shiranami horizon: "+err);
    }
},4);
