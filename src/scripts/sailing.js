import "./horizon.js";
import { berthAxis, berthGuide } from "./joint.js";
import "./raptor.js";
import "./deck.js";
import { issueLights } from "./lights.js";
import { issueHorn } from "./horn.js";
import { system, world } from "@minecraft/server";

// Forward targets in blocks per second, at 20 simulation ticks per second.
const limits = new Map([
    ["realship:tender",20],["realship:asazuki",26],["realship:mogami",28],["realship:shirase",16],["realship:lcac",27],["realship:osumi",20],
    ["realship:shiranami", 26],
    ["realship:kuroshio", 22],
    ["realship:asahi", 19],
    ["realship:hayate", 30],
]);
const dive = __DIVE__;
const version = "__VERSION__";
const sessions = new Map();
const engines = new Map();

function waterAt(ship,dy) {
    const pos=ship.location;
    const b=ship.dimension.getBlock({x:pos.x,y:Math.floor(pos.y+dy),z:pos.z});
    return b?.typeId==="minecraft:water" || b?.typeId==="minecraft:flowing_water";
}
function drive(ship,limit) {
    const submarine=ship.typeId==="realship:kuroshio";
    // A surfaced hull can bob above the water for a tick. Do not restart
    // acceleration at each crest, or divert forward thrust into the air.
    const surface=submarine && (!dive || !waterAt(ship,1.1));
    if (!ship.isInWater && !(submarine && waterAt(ship,-.95))) {
        engines.delete(ship.id);
        return limit;
    }
    if (surface) limit=30;
    const ride=ship.getComponent("minecraft:rideable");
    const pilot=ride.getRiders()[ride.controllingSeat];
    if (!pilot?.inputInfo) return limit;
    const input=pilot.inputInfo.getMovementVector(),view=pilot.getViewDirection();
    const diveAxis=submarine && dive && (!surface || view.y<-.16);
    const {x,y,z}=ship.getVelocity(),pos=ship.location;
    const forward=Math.min(1,Math.max(0,input.y)),max=limit/20;
    const vertical=diveAxis?view.y:0;
    let state=engines.get(ship.id);
    if (!state || state.pilot!==pilot.id) {
        state={pilot:pilot.id,target:0,previous:pos,bias:0,command:0};
        engines.set(ship.id,state);
    }
    const dx=pos.x-state.previous.x,dz=pos.z-state.previous.z;
    const actual=Math.hypot(dx,diveAxis?pos.y-state.previous.y:0,dz);
    state.previous=pos;
    if (forward<.04) {
        const reverse=input.y<-.08;
        const horizontal=Math.hypot(x,z);
        const movingAhead=x*view.x+z*view.z>0;
        // Coast in the last direction of travel, never toward a moving camera.
        // Cap by observed displacement so hitting the dock cancels stored speed.
        const prior=Math.min(state.target,Math.hypot(dx,dz),max);
        const glide=Math.max(0,prior-max/(reverse?22:100));
        state.target=state.command=glide;
        state.bias=0;
        if (horizontal>.0001 && (!reverse || movingAhead) && Math.abs(input.x)<.1) {
            const factor=glide/horizontal-1;
            ship.applyImpulse({x:x*factor,y:diveAxis?-y:0,z:z*factor});
        } else {
            state.target=state.command=0;
            if (diveAxis && Math.abs(y)>.001) ship.applyImpulse({x:0,y:-y,z:0});
        }
        return limit;
    }
    if (actual>.001 && actual<2*max) {
        const error=Math.max(-.25,Math.min(.45,actual-state.command));
        state.bias+=.24*(error-state.bias);
    }
    // Full forward takes six seconds from rest. Ease off with partial input too.
    const goal=max*forward*forward;
    state.target=Math.min(max,Math.max(state.target-max/65,Math.min(goal,state.target+max/120)),actual+.12);
    const speed=Math.max(0,Math.min(max,state.target-state.bias));
    state.command=speed;
    const length=Math.hypot(view.x,vertical,view.z);
    if (length>.0001) {
        const thrust=speed/length;
        // The client's look vector can still reflect the previous yaw. Use the
        // held heading for horizontal thrust without changing the dive angle.
        const axis=berthAxis(pilot,ship);
        const horizontal=axis ? Math.hypot(view.x,view.z)*thrust : 0;
        ship.applyImpulse({x:(axis?axis.x*horizontal:view.x*thrust)-x,
            y:diveAxis?vertical*thrust-y:0,z:(axis?axis.z*horizontal:view.z*thrust)-z});
    }
    return limit;
}

function showSpeed(player, ship, limit) {
    let session = sessions.get(player.id);
    if (!session || session.id !== ship.id) {
        session = { id: ship.id, last: ship.location, ticks: 0, distance: 0 };
        sessions.set(player.id, session);
        session.hint = issueHorn(player, ship);
        session.lights = issueLights(player, ship);
        player.onScreenDisplay.setActionBar(`§bRealship ${version}  §f最大 ` + limit + " ブロック/秒");
        return;
    }
    const pos = ship.location;
    const last = session.last;
    const dy = dive && ship.typeId === "realship:kuroshio" ? pos.y - last.y : 0;
    session.distance += Math.hypot(pos.x - last.x, dy, pos.z - last.z);
    session.last = pos;
    session.ticks++;
    if (session.ticks%2) return;
    const guide=berthGuide(player,ship);
    const elapsed=session.ticks%10 || 10;
    if (guide) {
        const speed=(session.distance*20/elapsed).toFixed(1);
        player.onScreenDisplay.setActionBar(guide+"  §f"+speed+" b/s");
    } else if (elapsed===10) {
        const speed = (session.distance * 2).toFixed(1);
        if (session.ticks <= 160 || session.distance > .05) {
            const hint = session.ticks <= 80 && session.hint ? session.hint : session.lights;
            const label = session.ticks <= 160 && hint ? hint : "Realship " + version;
            player.onScreenDisplay.setActionBar(`§b${label}  §f${speed} ブロック/秒`);
        }
    }
    if (elapsed===10) session.distance=0;
}

system.runInterval(() => {
    const handled = new Set();
    const aboard = new Set();
    for (const player of world.getAllPlayers()) {
        try {
            const ship = player.getComponent("minecraft:riding")?.entityRidingOn;
            let limit = ship && limits.get(ship.typeId);
            if (!limit) continue;
            aboard.add(player.id);
            if (!handled.has(ship.id)) {
                handled.add(ship.id);
                limit=drive(ship, limit);
            }
            showSpeed(player, ship, limit);
        } catch (error) {
            if (system.currentTick % 100 === 0) console.warn("Realship: " + error);
        }
    }
    for (const id of sessions.keys()) if (!aboard.has(id)) sessions.delete(id);
    for (const id of engines.keys()) if (!handled.has(id)) engines.delete(id);
}, 1);
