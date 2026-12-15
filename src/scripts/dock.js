// One real entity in each bay. Both sides remember the link across a save.
import { world, system } from "@minecraft/server";
import { frame, visit } from "./deck.js";

export const kind=e=>e?.typeId?.split(":")[1];
export const riding=p=>p.getComponent("minecraft:riding")?.entityRidingOn;
export const riders=e=>e.getComponent("minecraft:rideable")?.getRiders() ?? [];
export const speed=e=>{const v=e.getVelocity();return 20*Math.hypot(v.x,v.z);};
export const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y,a.z-b.z);
export const tell=(p,msg)=>p.onScreenDisplay.setActionBar("§bしらなみ  §f"+msg);
export const nearby=(p,family,r)=>p.dimension.getEntities({families:[family],location:p.location,maxDistance:r})
    .sort((a,b)=>dist(a.location,p.location)-dist(b.location,p.location));
export const hasCargo=e=>e.getDynamicProperty("realship:cargo");
const host=e=>e.getDynamicProperty("realship:carrier");
const active=new Map(), lifts=new Map();
export const busy=e=>lifts.has(e.id);
export const rotors=["sh60k","ch47","v22","mh225"];
const pads={
    shiranami:{label:"あたご",slot:[0,2.36,23.5],half:1.85,front:20.6,aft:26.7,types:rotors},
    asazuki:{label:"あさづき",slot:[0,2.38,21.45],half:1.66,front:18.5,aft:24.8,types:["mh225"]}
};
export const helipad=e=>pads[kind(e)];
const slots={asahi:[3.45,4.44,17.48],osumi:[.81,3.12,23],lcac:[0,1.09,.03],c2:[0,.59,4.12],tug:[0,.025,2.45]};
export const isBay=e=>!!helipad(e)||Object.prototype.hasOwnProperty.call(slots,kind(e));
// From the aircraft anchor to the front edge, including the parked rotors.
const nose={mh225:3.2,p1:3.63,c2:3.27,sh60k:3.32,ch47:4.25,v22:2.38,f22:2.41,f35b:2.08,f15j:2.08,blue:1.62};
function slot(e,c) {
    let [x,h,z]=helipad(e)?.slot??slots[kind(e)];
    // Keep the tail clear of the stern flag. Aircraft origins sit under the cockpit.
    if (kind(e)==="shiranami" && ["v22","ch47"].includes(kind(c))) z=21.92;
    if (kind(e)==="tug") z+=(nose[kind(c)]??4.25)*frame(c).sz;
    if (kind(e)==="asahi") h-=3.3*(lifts.get(e.id)?.progress??Number(e.getProperty("realship:lowered")));
    const at=frame(e).world(x,h,z); at.y+=.016;return at;
}
export function deckUnder(e) {
    for (const ship of nearby(e,"realship",69)) {
        const pad=helipad(ship);
        if ((!pad && kind(ship)!=="asahi") || riders(ship).length || speed(ship)>=.9) continue;
        const {x,z}=frame(ship).local(e.location);
        if (pad) {
            // Only the flat, painted aft deck. Never catch an aircraft over the CIC.
            if (!pad.types.includes(kind(e)) || Math.abs(x)>pad.half || z<pad.front || z>pad.aft || hasCargo(ship) ||
                Math.abs(ship.getVelocity().y)>=.14) continue;
            const target=slot(ship,e),gap=e.location.y-target.y;
            if (gap>=-.55 && gap<9) return {ship,pad,target,gap};
            continue;
        }
        if (x<1.61 || x>8 || z< -22 || z>39.4) continue;
        if (z>14 && z<25.5 && (busy(ship)||ship.getProperty("realship:lowered"))) continue;
        const y=frame(ship).world(0,4.44,0).y+.02;
        const gap=e.location.y-y;
        if (gap>=-.46 && gap<9) return {ship,y,gap};
    }
}
function clear(h,c) {
    active.delete(h.id);
    h.setDynamicProperty("realship:cargo",undefined);
    if (c && host(c)===h.id) {
        c.setDynamicProperty("realship:carrier",undefined);
        c.triggerEvent("realship:release");
    }
}
function follow(h,c) {
    const pos=slot(h,c),angle=h.getRotation().y;
    if (dist(pos,c.location)>.006 || Math.abs(angle-c.getRotation().y)>.1) {
        c.teleport(pos,{rotation:{x:0,y:angle},keepVelocity:false});
    }
}
export function attach(h,c) {
    if (helipad(h) && (!helipad(h).types.includes(kind(c)) || riders(h).length || !stop(h))) return false;
    if (hasCargo(h)||host(h)||host(c)||hasCargo(c)||riders(c).length || busy(h)) return false;
    h.setDynamicProperty("realship:cargo",c.id);
    c.setDynamicProperty("realship:carrier",h.id);
    try {
        if (helipad(h)) c.clearVelocity();
        c.triggerEvent("realship:park");
        follow(h,c);
        active.set(h.id,h);
        return true;
    } catch(e) {clear(h,c);throw e;}
}
export function launch(e) {
    const id=host(e);
    if (!id) return true;
    const h=world.getEntity(id);
    if (helipad(h)?.types.includes(kind(e))) {
        if (hasCargo(h)!==e.id || riders(h).length || !stop(h)) return false;
        clear(h,e);
        return true;
    }
    if (!h || kind(h)!=="asahi" || busy(h) || h.getProperty("realship:lowered") || speed(h)>.9) return false;
    clear(h,e);
    e.triggerEvent("realship:park");
    return true;
}
function stop(e) {
    return speed(e)<.95 && Math.abs(e.getVelocity().y)<.14;
}
export function deploy(p,h) {
    const coast=kind(h)==="asazuki",id=coast?"realship:mh225":"realship:f35b",name=coast?"MH225":"F-35B";
    if (hasCargo(h)||busy(h)||!stop(h)||riders(h).length) return tell(p,"停船して甲板を空けてください");
    const creative=String(p.getGameMode()).toLowerCase()==="creative";
    const bag=p.getComponent("minecraft:inventory").container;
    let i=0;
    while (i<bag.size && bag.getItem(i)?.typeId!==id+"_kit") i++;
    if (!creative && i===bag.size) return tell(p,name+" の設置用アイテムが必要です");
    if (coast && !visit(p,h,"apron")) return tell(p,"後部甲板の空間を確認してください");
    const c=h.dimension.spawnEntity(id,slot(h));
    try {
        if (!attach(h,c)) return c.remove();
        if (!creative) bag.setItem(i,undefined);
        tell(p,name+" を固定しました");
    } catch(e) {clear(h,c);c.remove();throw e;}
}
export function elevator(p,h) {
    if (!stop(h)||busy(h)||riders(h).length) return tell(p,"停船して甲板に降りてください");
    const c=hasCargo(h)&&world.getEntity(hasCargo(h));
    if (c && riders(c).length) return tell(p,"先に機体から降りてください");
    const lowered=!!h.getProperty("realship:lowered");
    if (!visit(p,h,lowered?"deck":"hangar")) return tell(p,"移動先の空間を確認してください");
    h.setProperty("realship:lowered",!lowered);
    lifts.set(h.id,{start:system.currentTick,from:Number(lowered),progress:Number(lowered)});
    tell(p,lowered?"リフト上昇中":"格納庫へ下降中");
}
export function board(p,h) {
    const c=hasCargo(h)&&world.getEntity(hasCargo(h));
    const pad=helipad(h);
    if (pad && (!c || riding(p) || !stop(h) || riders(h).length || host(c)!==h.id))
        return tell(p,"停船してからヘリに搭乗してください");
    if (!pad && (!c || riding(p) || !stop(h) || riders(h).length || busy(h) || h.getProperty("realship:lowered")))
        return tell(p,"甲板に上げてから搭乗できます");
    // Line up on the painted stripe, clear of the island, before boarding.
    const ride=c.getComponent("minecraft:rideable");
    if (!pad) {
        const lane=frame(h).world(4.96,4.44,17.48);lane.y+=.02;
        c.teleport(lane,{rotation:{x:0,y:h.getRotation().y},keepVelocity:false});
    }
    p.setRotation?.({x:0,y:h.getRotation().y});
    if (!ride.addRider(p)) {follow(h,c);tell(p,"機体の近くで搭乗してください");}
}
export function yard(p,h) {
    const k=kind(h),tug=k==="tug",carrier=k==="asahi";
    if (!stop(h)||busy(h)) return tell(p,"停止してから操作してください");
    if (host(h)) return tell(p,"この車両は輸送中です");
    if (!tug&&!carrier&&!h.getProperty("realship:open")) return tell(p,"後部ドアを開いてください");
    if (carrier && h.getProperty("realship:lowered")) return tell(p,"リフトを上げてください");
    if (hasCargo(h)) {
        const c=world.getEntity(hasCargo(h));
        if (!c || host(c)!==h.id) return tell(p,"積載対象を読み込めません");
        if (riders(c).length) return tell(p,"乗員がいます");
        if (tug) {clear(h,c);return tell(p,"牽引解除");}
        const aft={osumi:32+8/frame(h).sz,lcac:6+5/frame(h).sz,c2:17}[k];
        const dest=frame(h).world(0,0,aft);dest.y=h.location.y;
        let floor;
        for (let y=Math.floor(dest.y+2);y>=Math.floor(dest.y-3);y--) {
            const block=h.dimension.getBlock({...dest,y});
            if (!block || block.isAir) continue;
            if (!block.isLiquid || kind(c)==="amphib") floor=y+1;
            break;
        }
        if (floor===undefined || !c.tryTeleport({...dest,y:floor+.04},{keepVelocity:false,checkForBlocks:true}))
            return tell(p,"後方に平地が必要です。水上に降ろせるのは水陸両用車のみです");
        clear(h,c);
        return tell(p,"荷降ろし完了");
    }
    const list=nearby(h,tug||carrier?"realship_aircraft":"realship_ground",carrier?69:k==="osumi"?60:k==="lcac"?25:17);
    const c=list.find(e=>e.id!==h.id&&!host(e)&&!hasCargo(e)&&stop(e)&&!riders(e).length&&
        (tug || (carrier ? kind(e)==="f35b" && deckUnder(e)?.ship.id===h.id :
            k!=="lcac" || !["truck","tanker"].includes(kind(e)))));
    tell(p,c&&attach(h,c)?"固定しました  "+kind(c):"近くに積載できる空の機体・車両がありません");
}
system.runInterval(()=>{
    for (const [id,lift] of lifts) {
        const t=Math.min(1,(system.currentTick-lift.start)/40);
        lift.progress=lift.from?1-t:t;
        if (t>=1) lifts.delete(id);
    }
    if (system.currentTick%25===0) for (const p of world.getAllPlayers()) {
        for (const family of ["realship","realship_aircraft","realship_ground"])
            for (const e of nearby(p,family,75)) if (isBay(e)&&hasCargo(e)) active.set(e.id,e);
    }
    for (const [id,h] of active) {
        try {
            if (!h.isValid() || !hasCargo(h)) {active.delete(id);continue;}
            const c=world.getEntity(hasCargo(h));
            if (!c) continue;
            if (host(c)!==h.id) {clear(h);continue;}
            if (riders(c).length) {
                if ((kind(h)==="asahi"||helipad(h)) && launch(c)) continue;
                c.getComponent("minecraft:rideable").ejectRiders();
            }
            follow(h,c);
        } catch (error) {if (system.currentTick%100===0) console.warn("Joint dock "+error);}
    }
},1);
world.afterEvents.entityDie.subscribe(({deadEntity:e})=>{
    try {
        const h=host(e) && world.getEntity(host(e));
        if (h && hasCargo(h)===e.id) clear(h);
        const c=hasCargo(e)&&world.getEntity(hasCargo(e));
        if (c) {c.setDynamicProperty("realship:carrier",undefined);c.triggerEvent("realship:release");}
        active.delete(e.id);
    } catch {}
});
