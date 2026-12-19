// Stationary deck support. World blocks and the player's abilities are never edited.
import { system, world } from "@minecraft/server";

const TILE = "realship:deck_support";
// The .76-wide collision boxes stay parallel to world axes at every heading.
const STEP = .78;
const CLEARANCE = .012;
const SETTLE_TICKS = 3;
const HEIGHT = .10;
const plans = {
    "realship:tender": {
        start:[0,-1.06], stations:[[-2.02,.13],[-1.48,.51],[-1.1,.595],[1.22,.595],[1.49,.45]],
        level:()=>.71
    },
    "realship:asazuki": {
        start:[0,20.7], stations:[[-13.38,.06],[-12.25,.61],[-10.34,1.22],[-8.85,1.57],[-5.21,2.04],[-2.23,2.24],
            [9.14,2.24],[16.21,2.23],[23.6,2.18],[27.11,1.99]],
        level(x,z) {
            if (z>=17.08 && z<=26.54 && Math.abs(x)<1.99) return 2.38;
            if (z>=10.69 && z<=16.34 && Math.abs(x)<2.09) return 5.273;
            if (Math.abs(x)<.368 && Math.abs(z)<.313) return 6.326;
            if (z>=-1.86 && z<=1.86 && Math.abs(x)<2.1) return 5.926;
            if (z>=-2.62 && z<6.46 && Math.abs(x)<1.96) return 4.782;
            if (z>=-3.09 && z<8.21 && Math.abs(x)<2.1) return 3.572;
            if (z>=8.21 && z<10.69 && Math.abs(x)<1.215) return 3.942;
            if (z>=-5.56 && z<=-3.51 && Math.abs(x)<1) return 2.95;
            return 2.33;
        }
    },
    "realship:mogami": {
        start:[0,16], stations:[[-13,.13],[-9,1.83],[-4,2.6],[7,2.68],[21,2.17]],
        level(x,z) {
            const w=Math.abs(x);
            if (w<1.88 && z>-2.27 && z<1.63) return 5.725;
            if (w<1.93 && z>=1.63 && z<6.08) return 4.89;
            if (w<1.94 && z>=6.08 && z<12.62) return 4.63;
            return 2.29;
        }
    },
    "realship:osumi": {
        start:[1,12], stations:[[-18,.27],[-13,3.25],[-8,4.08],[12,4.15],[32,3.86]],
        level(x,z) {
            const w=Math.abs(x+2.04);
            if (w<1.49 && z>-2.68 && z<1.51) return 6.765;
            if (w<1.28 && z>=1.51 && z<5.84) return 5.621;
            if (w<1.29 && z>=5.84 && z<7.91) return 6.317;
            return 3.09;
        }
    },
    "realship:shirase": {
        start:[0,19], stations:[[-12,.478],[-9,2.81],[-4,3.66],[15,3.67],[24,3.12]],
        level(x,z) {
            const w=Math.abs(x);
            if (w<3.02 && z>-4.35 && z<.52) return 7.06;
            if (w<3.12 && z>=.52 && z<4.73) return 5.916;
            if (w<2.52 && z>=4.73 && z<10.12) return 6.677;
            if (w<2.68 && z>=10.12 && z<15.07) return 5.177;
            return 2.83;
        }
    },
    "realship:lcac": {start:[0, 3],stations:[[-5, 3.17], [6, 3.17]],level:(x,z)=>Math.abs(x)>1.67&&z>-4.02&&z<2.2?2.86:1.08},

    // Local +Z is aft. Each station gives Z and half breadth at the walking surface.
    "realship:shiranami": {
        start:[0,22.4], stations:[[-15.5,.29],[-13.89,.78],[-8.06,1.97],[-3.47,2.55],
            [1.12,2.8],[8.06,2.86],[14.11,2.8],[20.72,2.68],[25.54,2.5],[28.4,2.32]],
        level(x,z) {
            const w=Math.abs(x);
            if (z>19.15) return 2.36;
            if (z>13.23) return w<2.14 ? 4.49 : 2.34;
            if (z>4.26) return w<1.86 ? 3.47 : 2.53;
            if (z>=-3.46) return w<2.27 ? 6.87 : 3.46;
            if (z>=-4.5 && w<1.64) return 3.32;
            if (z>=-8.83 && z<=-5.47 && w<1.09) return 2.64;
            if (Math.abs(z+11.2)<.72 && w<.67) return 3.53;
            return 2.54;
        }
    },
    "realship:hayate": {
        start:[0,13.44], stations:[[-9.14,.14],[-7.42,.66],[-4.94,1.15],[-2.11,1.46],
            [.23,1.54],[6.67,1.54],[10.36,1.53],[14.35,1.47],[16.61,1.37]],
        level(x,z) {
            const w=Math.abs(x);
            if (z>=10.86) return 1.76;
            if (z>=9.23 && z<10.07 && w<1.09) return 2.27;
            if (z>=5.98 && z<8.94 && w>.46 && w<1.34) return 2.24;
            if (z>=-2.1 && z<=6.15) {
                if (w>1.04 || z>5.47) return 2.57;
                if (z<1.19) return 4.16;
                return 3.45;
            }
            if (z>=-2.5 && z<-2.1 && w<.9) return 2.57;
            if (Math.abs(z+5.33)<.53 && w<.45) return 2.49;
            return 1.68;
        }
    },
    "realship:asahi": {
        start:[4.96,8.25], center:3.45, stations:[[-26.41,3.08],[-20.5,5.13],[40.93,5.13]],
        level(x,z) {
            if (Math.abs(x)<1.32 && z>=-3.28 && z<=13.76) {
                if (z<1.84) return 8.72;
                if (z>11.04) return 8.16;
                return 6.62;
            }
            return 4.44;
        }
    },
    "realship:kuroshio": {
        start:[0,-5.3], stations:[[-7.92,.38],[-6.85,.53],[-4.1,.64],[3.3,.64],
            [7.1,.585],[8.1,.48],[9.03,.38]],
        level(x,z) {
            if (z>=-1.98 && z<=2.65 && Math.abs(x)<.47) return 4.29;
            if (z<-6.89) return 1.81;
            if (z<-4.1) return 1.85;
            if (z>8.1) return 1.69;
            return z>7.1 ? 1.81 : 1.88;
        }
    }
};

function floorAt(plan,x,z) {
    const row=plan.stations;
    if (z<row[0][0]) return undefined;
    for (let i=1;i<row.length;i++) {
        const [b,w]=row[i];
        if (z>b) continue;
        const [a,u]=row[i-1];
        if (Math.abs(x-(plan.center||0)) > u+(w-u)*(z-a)/(b-a)) return undefined;
        return plan.level(x,z);
    }
}

// Scale hull attachments about the waterline and aircraft about the wheels.
const hullScale = {};
const aircraftScale = {};
export function frame(ship) {
    const hull=hullScale[ship.typeId],air=aircraftScale[ship.typeId]??1;
    const [sx,sy,sz]=hull??[air,air,air];
    const height=h=>hull ? .36+(h-.36)*sy : h*sy;
    const yaw=ship.getRotation().y*Math.PI/180;
    const c=Math.cos(yaw),s=Math.sin(yaw),o=ship.location;
    return {o,c,s,sx,sy,sz,height,
        world(x,h,z) { return {x:o.x+c*x*sx+s*z*sz,y:o.y+height(h),z:o.z+s*x*sx-c*z*sz}; },
        local(p) { return {x:(c*(p.x-o.x)+s*(p.z-o.z))/sx,z:(s*(p.x-o.x)-c*(p.z-o.z))/sz}; }
    };
}

function stopped(ship) {
    const v=ship.getVelocity();
    return Math.hypot(v.x,v.z)<.045 && Math.abs(v.y)<.19 &&
        ship.getComponent("minecraft:rideable").getRiders().length===0;
}
function exposed(dimension,p) {
    const block=dimension.getBlock({x:Math.floor(p.x),y:Math.floor(p.y+.04),z:Math.floor(p.z)});
    return block && !block.isLiquid;
}

const walkers=new Map();
const lastRide=new Map();
// Floors are local to each player. Keep a small patch ready on approach,
// including while walking off a pier or flying down onto an unvisited deck.
const approaching=new Map();

function drop(tile) {
    try { tile.remove(); } catch { /* Already unloaded or expired. */ }
}
function clearApproach(id) {
    const a=approaching.get(id);
    if (a) for (const tile of a.tiles.values()) drop(tile);
    approaching.delete(id);
}
function leave(id) {
    clearApproach(id);
    const state=walkers.get(id);
    if (state?.room) drop(state.room);
    if (state) for (const tile of state.tiles.values()) drop(tile);
    walkers.delete(id);
}

// Anchor a stationary grid to the landing spot. Rotate only the deck sample,
// never the grid: the native collision boxes have no yaw. Keep the middle
// tile across patch changes and do not insert a new ledge inside the player.
function patch(state,pos) {
    const {plan,base,ship,tiles,anchor}=state;
    const live=new Map();
    const col=Math.round((pos.x-anchor.x)/STEP),row=Math.round((pos.z-anchor.z)/STEP);
    for (let i=col-1;i<=col+1;i++) for (let j=row-1;j<=row+1;j++) {
        const tx=anchor.x+i*STEP,tz=anchor.z+j*STEP;
        const local=base.local({x:tx,z:tz});
        const h=floorAt(plan.support ?? plan,local.x,local.z);
        if (h===undefined || (h-state.level)*base.sy>.55 || (state.level-h)*base.sy>1.22) continue;
        const top=base.o.y+base.height(h);
        const key=i+","+j;
        live.set(key,{x:tx,y:top-HEIGHT,z:tz});
    }
    for (const [key,tile] of tiles) if (!live.has(key)) {
        drop(tile);
        tiles.delete(key);
    }
    for (const [key,p] of live) {
        let tile=tiles.get(key);
        if (tile && !tile.isValid()) {
            tiles.delete(key);
            tile=undefined;
        }
        if (!tile) {
            if (p.y+HEIGHT>pos.y+.001 && Math.abs(p.x-pos.x)<.69 && Math.abs(p.z-pos.z)<.69) continue;
            tile=ship.dimension.spawnEntity(TILE,p);
            tiles.set(key,tile);
        }
        if (state.tick%40===0) tile.triggerEvent("realship:refresh");
    }
}

function deckPlan(ship,override) {
    let plan=override || plans[ship.typeId];
    // Put dismounts beside a parked helicopter, including returns from the CIC.
    if (["realship:shiranami","realship:asazuki"].includes(ship.typeId) && !plan.inside && ship.getDynamicProperty?.("realship:cargo"))
        plan={...plan,start:[1.52,plan.start[1]]};
    if (ship.typeId==="realship:asahi" && plan && !plan.inside) {
        const deck=plan;
        plan={...deck,level:(x,z)=>z>14 && z<25.5 && Math.abs(x-3.45)<3.31 && ship.getProperty("realship:lowered") ? 1.14 : deck.level(x,z)};
    }
    return plan;
}
function enter(player,ship,dismount,override) {
    const plan=deckPlan(ship,override);
    if (!plan || player.dimension.id!==ship.dimension.id || !stopped(ship)) return false;
    const base=frame(ship),p=player.location;
    let {x,z}=base.local(p);
    if (dismount) {
        // Never recall a player who teleported away, died, or changed dimensions.
        if (Math.hypot(x,z)>(override?46:7) || Math.abs(p.y-base.o.y)>(override?23:18)) return false;
        [x,z]=plan.start;
    }
    const h=floorAt(plan,x,z);
    if (h===undefined) return false;
    const at=base.world(x,h,z);
    const gap=p.y-at.y;
    if (!dismount && (gap<-.32 || gap>2.3 || player.isFlying || player.isGliding || player.getVelocity().y>.08)) return false;
    if (!exposed(ship.dimension,at)) return false;
    const ready=approaching.get(player.id);
    const reuse=!dismount && ready && ready.ship.id===ship.id && ready.level===h;
    if (reuse) approaching.delete(player.id);
    else clearApproach(player.id);
    const state={plan,base,ship,tiles:reuse?ready.tiles:new Map(),tick:0,level:h,held:0,ready:false,
        anchor:reuse?ready.anchor:at,last:at,settling:dismount};
    walkers.set(player.id,state);
    const landing={...at,y:at.y+CLEARANCE};
    // On dismount the rider is over the ship origin, well away from the
    // landing. Send the stationary floor to the client before moving the rider.
    const prepare=dismount && Math.hypot(p.x-at.x,p.z-at.z)>2.5;
    if (prepare) patch(state,landing);
    if (dismount || gap<0) {
        if (!player.tryTeleport(landing,{checkForBlocks:true,keepVelocity:false})) {
            leave(player.id);
            return false;
        }
        if (dismount) player.clearVelocity();
    }
    if (!prepare) patch(state,gap<0 || dismount ? landing : p);
    player.onScreenDisplay.setActionBar("§b甲板  §f静止してしゃがみを1秒間続けると乗艦");
    return true;
}

function walk(player,state) {
    const {ship,base,plan}=state;
    if (!ship.isValid() || ship.dimension.id!==player.dimension.id || !stopped(ship)) return leave(player.id);
    const pos=player.location,now=frame(ship);
    if (Math.hypot(now.o.x-base.o.x,now.o.z-base.o.z)>.34 ||
        Math.abs(now.o.y-base.o.y)>.42 || Math.hypot(now.s-base.s,now.c-base.c)>.018)
        return leave(player.id);
    const {x,z}=base.local(pos);
    const h=floorAt(plan,x,z);
    if (state.room && state.tick%40===0) state.room.triggerEvent("realship:refresh");
    if (h===undefined && plan.inside && Math.abs(pos.y-state.last.y)<2.5 && Math.hypot(pos.x-state.last.x,pos.z-state.last.z)<1.5) {
        player.tryTeleport({...state.last,y:state.last.y+CLEARANCE},{keepVelocity:false,checkForBlocks:true});
        return;
    }
    if (h===undefined) return leave(player.id);
    const at=base.world(x,h,z);
    const dy=pos.y-at.y;
    state.tick++;
    // A late dismount impulse can arrive after tryTeleport. Cancel it once,
    // only at the original landing point, then hand control back to Bedrock.
    if (state.settling) {
        if (state.tick>SETTLE_TICKS || Math.hypot(pos.x-state.anchor.x,pos.z-state.anchor.z)>.32)
            state.settling=false;
        else if (dy>=0 && dy<.65 && player.getVelocity().y>.08) {
            state.settling=false;
            player.clearVelocity();
            if (dy>.04 && !player.tryTeleport({...at,y:at.y+CLEARANCE},{checkForBlocks:true,keepVelocity:false}))
                leave(player.id);
            return;
        }
    }
    if (dy<-.66 && (h-state.level)*base.sy>.66 && Math.hypot(state.last.x-pos.x,state.last.z-pos.z)<.8) {
        // Stop at the wall of a deckhouse instead of dropping through the hull.
        if (!player.tryTeleport({...state.last,y:state.last.y+CLEARANCE},{checkForBlocks:true,keepVelocity:false}))
            leave(player.id);
        return;
    }
    if (dy>2.55 || dy<-.66 || !exposed(ship.dimension,at)) return leave(player.id);
    if (Math.abs(dy)<.3) state.last=at;
    state.level=h;
    patch(state,pos);
    const move=player.inputInfo.getMovementVector();
    const still=Math.hypot(move.x,move.y)<.05;
    if (!state.settling && !player.isSneaking) state.ready=true;
    if (state.ready && player.isSneaking && still && Math.abs(dy)<.3) {
        if (++state.held>=20) {
            if (ship.getComponent("minecraft:rideable").addRider(player)) return leave(player.id);
            state.held=0;
        }
    } else state.held=0;
    // A narrow seam or a late client collision update can miss a step. Only
    // correct a short downward slip, never lock the camera or place blocks.
    if (dy<-.12 && player.getVelocity().y<=0 && !player.isOnGround &&
        state.tick-(state.lastCorrection ?? -10)>=10) {
        state.lastCorrection=state.tick;
        if (!player.tryTeleport({...at,y:at.y+CLEARANCE},{keepVelocity:false,checkForBlocks:true}))
            leave(player.id);
    }
}

function prepare(player,ships) {
    const p=player.location,v=player.getVelocity();
    for (const ship of ships) {
        if (!plans[ship.typeId] || !stopped(ship)) continue;
        const base=frame(ship),plan=deckPlan(ship);
        // Include the next step even if the player is still above the quay.
        for (const lead of [0,2]) {
            const ahead={x:p.x+(v.x||0)*lead,y:p.y,z:p.z+(v.z||0)*lead};
            const {x,z}=base.local(ahead),h=floorAt(plan,x,z);
            if (h===undefined) continue;
            const at=base.world(x,h,z),gap=p.y-at.y;
            if (gap<-.05 || gap>Math.max(5,-v.y*2+1) || !exposed(ship.dimension,at)) continue;
            let a=approaching.get(player.id);
            if (!a || a.ship.id!==ship.id || Math.abs(base.o.y-a.base.o.y)>.1 ||
                Math.hypot(base.o.x-a.base.o.x,base.o.z-a.base.o.z)>.15 ||
                Math.hypot(base.s-a.base.s,base.c-a.base.c)>.01 || a.level!==h) {
                clearApproach(player.id);
                a={ship,base,plan,anchor:at,tiles:new Map(),level:h,tick:0};
                approaching.set(player.id,a);
            }
            patch(a,ahead);
            a.tick++;
            return;
        }
    }
    clearApproach(player.id);
}

function update(player) {
    const id=player.id;
    const mount=player.getComponent("minecraft:riding")?.entityRidingOn;
    const previous=lastRide.get(id);
    if (mount) {
        leave(id);
        if (plans[mount.typeId]) lastRide.set(id,mount);
        else lastRide.delete(id);
        return;
    }
    lastRide.delete(id);
    if (String(player.getGameMode()).toLowerCase()==="spectator" ||
        player.getComponent("minecraft:health")?.currentValue<=0) return leave(id);
    if (previous?.isValid() && !walkers.has(id) && !player.isFlying && !player.isGliding) {
        // Park an empty tender under the departing rider before laying its floor.
        if (previous.typeId==="realship:tender" && !previous.getComponent("minecraft:rideable").getRiders().length)
            previous.clearVelocity();
        return enter(player,previous,true);
    }
    const state=walkers.get(id);
    if (state && !player.isFlying && !player.isGliding) return walk(player,state);
    if (state) leave(id);
    const nearby=player.dimension.getEntities({families:["realship"],location:player.location,maxDistance:69});
    for (const ship of nearby) if (enter(player,ship,false)) return;
    prepare(player,nearby);
}

system.runInterval(()=>{
    const present=new Set();
    for (const player of world.getAllPlayers()) {
        present.add(player.id);
        try { update(player); }
        catch (error) {
            leave(player.id);
            lastRide.delete(player.id);
            if (system.currentTick%100===0) console.warn("Realship deck: "+error);
        }
    }
    for (const id of approaching.keys()) if (!present.has(id)) clearApproach(id);
    for (const id of walkers.keys()) if (!present.has(id)) leave(id);
    for (const id of lastRide.keys()) if (!present.has(id)) lastRide.delete(id);
},1);

export function currentDeck(player) { return walkers.get(player.id)?.ship; }

// Use the same stations as the walking surface. Most ship origins sit under
// the bridge, well forward of midships and off centre on Izumo.
export function berthView(ship) {
    const plan=plans[ship.typeId],base=frame(ship),rows=plan.stations;
    const [bow,stern]=ship.typeId==="realship:kuroshio"?[-10.5,15.7]:[rows[0][0],rows[rows.length-1][0]];
    const center=base.world(plan.center??0,.36,(bow+stern)/2);
    center.y+=Math.max(10,6+(stern-bow)*base.sz*1.04);
    // Track the hull's midpoint, keeping north (-Z) up and east (+X) right.
    // Looking straight down keeps both grid axes parallel to the screen edges.
    return {location:center,rotation:{x:90,y:180}};
}

export function returnToBridge(player,ship) {
    if (!ship.isValid() || !plans[ship.typeId] || player.dimension.id!==ship.dimension.id ||
        player.isFlying || player.isGliding || player.getComponent("minecraft:riding")?.entityRidingOn ||
        player.getComponent("minecraft:health")?.currentValue<=0 ||
        String(player.getGameMode()).toLowerCase()==="spectator" || !stopped(ship)) return false;
    const deck=currentDeck(player);
    if (deck && deck.id!==ship.id) return false;
    // Keep the CIC or deck floor if Bedrock refuses the seat.
    const yaw=ship.getRotation().y;
    if (!ship.getComponent("minecraft:rideable").addRider(player)) return false;
    leave(player.id);
    lastRide.set(player.id,ship);
    player.setRotation({x:0,y:yaw});
    return true;
}

export function visit(player,ship,where="deck") {
    if (player.isFlying || player.isGliding || !stopped(ship) || player.getComponent("minecraft:riding")?.entityRidingOn) return false;
    let plan={...plans[ship.typeId]};
    if (where==="apron" && ship.typeId==="realship:asazuki") plan.start=[1.52,plan.start[1]];
    const izumo=ship.typeId==="realship:asahi";
    if (where==="hangar" && izumo) plan={inside:true,center:3.45,start:[1.03,12],stations:[[10,2.63],[29,2.63]],level:()=>1.14};
    if (where==="bridge" && izumo) plan={inside:true,start:[0,-1.48],stations:[[-2.08,1.11],[1.43,1.11]],level:()=>8.72};
    const {sx,sz}=frame(ship);
    if (where==="cic") {
        if (ship.typeId!=="realship:shiranami") return false;
        const row=points=>points.map(([z,w])=>[16.21+z/sz,w/sx]);
        plan={inside:true,support:{stations:row([[-2.09,1.27],[2.61,1.27]]),level:()=>1.2},
            start:[0,16.21+1.813/sz],stations:row([[-1.492,.518],[-1.186,.252],[1.632,.252],[1.963,.565],[2.076,.565]]),level:()=>1.2};
    }
    const offset=izumo ? [3.45,4.445,32] : [0,1.891,-5.85];
    if (where==="office") {
        const [x,y,z]=offset;
        plan={inside:true,center:x,start:[x,z+1.8/sz],stations:[[z-2.45/sz,1.83/sx],[z+2.54/sz,1.83/sx]],level:()=>y};
    }
    leave(player.id);
    if (!enter(player,ship,true,plan)) {
        if (where!=="deck") enter(player,ship,true,{...plans[ship.typeId]});
        return false;
    }
    if (where==="cic") {
        player.setRotation({x:0,y:ship.getRotation().y});
        player.onScreenDisplay.setActionBar("§bCIC  §f運用端末で甲板へ戻る");
    }
    if (where==="office") {
        const room=ship.dimension.spawnEntity("realship:office",frame(ship).world(...offset));
        walkers.get(player.id).room=room;
        room.setRotation({x:0,y:ship.getRotation().y});
    }
    return true;
}
