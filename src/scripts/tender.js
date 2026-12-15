// A stowed boat is a bone of the hull. Only a launched boat needs an entity.
// Keep the aircraft lift/helipad and the boat independent across world saves.
import { world } from "@minecraft/server";
import { frame, visit } from "./deck.js";
import { kind, riders, riding, speed, dist, tell } from "./dock.js";

const bays={shiranami:[0,5.65,8.61],asahi:[3.45,8,8.14]};
const OUT="realship:tender_out", BOAT="realship:tender_id", HOME="realship:home_id";
const lost=id=>"realship:lost_tender_"+id;

function moorings(h) {
    const [cx,side,z]=bays[kind(h)],f=frame(h);
    return [1,-1].map(sign=>f.world(cx+sign*side,.36,z));
}
function stopped(h) {
    return h.isInWater && !riders(h).length && speed(h)<.9 && Math.abs(h.getVelocity().y)<.14;
}
function water(h,point) {
    const dim=h.dimension,base=Math.floor(point.y);
    try {
        // Test the whole landing area, including headroom. Refuse lava, ice,
        // overhead blocks, shores and chunks which have not loaded yet.
        for (let y=base+1;y>=base-2;y--) {
            const sample=dim.getBlock({...point,y});
            if (!sample) return;
            if (sample.isAir) continue;
            for (let i=-3;i<=3;i++) for (let j=-3;j<=3;j++) {
                const x=Math.floor(point.x)+i,z=Math.floor(point.z)+j;
                const block=dim.getBlock({x,y,z});
                if (!["minecraft:water","minecraft:flowing_water"].includes(block?.typeId)) return;
                for(let dy=1;dy<=3;dy++) if (!dim.getBlock({x,y:y+dy,z})?.isAir) return;
            }
            return {...point,y:y+1.02};
        }
    } catch { /* No usable water here. Try the other side. */ }
}
function stow(h) {
    h.setDynamicProperty(BOAT,undefined);
    h.setProperty(OUT,false);
}
function lower(p,h) {
    if (riding(p) || !stopped(h) || h.getDynamicProperty(BOAT))
        return tell(p,"停船して甲板から操作してください");
    let pos;
    for (const point of moorings(h)) {
        pos=water(h,point);
        if (pos && !h.dimension.getEntities({location:pos,maxDistance:4.8,families:["realship"]}).length) break;
        pos=undefined;
    }
    if (!pos) return tell(p,"舷側に広い水面が必要です");
    const c=h.dimension.spawnEntity("realship:tender",pos);
    try {
        c.setRotation({x:0,y:h.getRotation().y});
        c.setDynamicProperty(HOME,h.id);
        h.setDynamicProperty(BOAT,c.id);
        h.setProperty(OUT,true);
        if (c.getComponent("minecraft:rideable").addRider(p)) return tell(p,"搭載艇  母艦の横に戻り、運用端末で回収");
    } catch { /* Undo a partial deployment below. */ }
    stow(h);
    c.remove();
    tell(p,"搭載艇に乗れませんでした。甲板からもう一度操作してください");
}
function retrieve(p,h,c) {
    if (!h?.isValid() || !c?.isValid() || h.dimension.id!==c.dimension.id ||
        c.getDynamicProperty(HOME)!==h.id || h.getDynamicProperty(BOAT)!==c.id)
        return tell(p,"母艦と搭載艇を近づけてください");
    if (!stopped(h) || speed(c)>1.5 || Math.abs(c.getVelocity().y)>.2)
        return tell(p,"母艦と搭載艇を止めてください");
    const range=Math.min(...moorings(h).map(q=>dist(q,c.location)));
    if (range>12) return tell(p,"母艦中央の舷側まで あと "+Math.ceil(range-12)+" ブロック");
    if (riders(c).some(r=>r.id!==p.id) || p.isFlying || p.isGliding)
        return tell(p,"搭載艇の乗員と飛行状態を確認してください");
    const ride=c.getComponent("minecraft:rideable"),aboard=riding(p)?.id===c.id;
    if (aboard) ride.ejectRiders();
    if (!visit(p,h)) {
        if (aboard) ride.addRider(p);
        return tell(p,"甲板に戻れません。上の空間を確認してください");
    }
    c.remove();
    stow(h);
    tell(p,"搭載艇を回収しました");
}

export function tenderMenu(p,e,button) {
    if (kind(e)==="tender") {
        const id=e.getDynamicProperty(HOME);
        if (id) button("搭載艇を回収して母艦へ",()=>retrieve(p,world.getEntity(id),e));
    } else if (bays[kind(e)] && !riding(p) && !p.isFlying) {
        const id=e.getDynamicProperty(BOAT);
        if (id && world.getDynamicProperty(lost(id))) {
            stow(e);
            world.setDynamicProperty(lost(id),undefined);
        }
        if (e.getDynamicProperty(BOAT)) {
            button("搭載艇を回収",()=>retrieve(p,e,world.getEntity(id)));
        } else button("搭載艇を降ろして乗る",()=>lower(p,e));
    }
}
world.afterEvents.entityDie.subscribe(({deadEntity:c})=>{
    if (c.typeId!=="realship:tender") return;
    const id=c.getDynamicProperty(HOME);
    if (!id) return;
    const h=world.getEntity(id);
    if (h && h.getDynamicProperty(BOAT)===c.id) stow(h);
    else if (!h) world.setDynamicProperty(lost(c.id),true);
});
