// Arcade flight controller. Speeds are in blocks/second, distances in blocks.
import { system, world } from "@minecraft/server";

import { deckUnder,launch,kind,attach,hasCargo } from "./dock.js";
// Gameplay tuning. The compact runway stays usable at the supplied airfield.
const standard={lift:18,run:9,max:48,slow:13,accel:20,thrust:7,brake:11,climb:.65,initial:6,turn:6};
const jets={
    f22:{...standard,label:"F-22"}, f35b:{...standard,label:"F-35B"},
    blue:{...standard,label:"T-4"}, f15j:{...standard,label:"F-15J"},
    c2:{label:"C-2",lift:16,run:10,max:32,slow:12,accel:14,thrust:4,brake:6,climb:.38,initial:3.5,turn:2.0},
    p1:{label:"P-1",lift:17,run:10,max:36,slow:13,accel:16,thrust:5,brake:7,climb:.46,initial:4.2,turn:2.6}
};
const last=new Map();
const HZ = 20;

// The cockpit sits about 8 blocks ahead of the tail. Leave space for the
// whole model on a 20-block strip, including one tick of forward travel.
const BRAKE = 22, HARD_BRAKE = 30;
const states = new Map();
const clamp = (x,lo,hi) => Math.max(lo,Math.min(hi,x));

function start(jet, pilot) {
    const mode = jet.getComponent("minecraft:variant")?.value ?? 0;
    const v = jet.getVelocity();
    const profile=jets[kind(jet)];
    return {pilot:pilot.id, profile, heading:pilot.getRotation().y, last:jet.location,
        speed:mode ? clamp(HZ*Math.hypot(v.x,v.z),8,profile.max) : 0,
        airborne:mode>0, gearUp:mode===2, roll:0, tick:0, climbing:0, braking:false, vy:0, drag:1};
}

// Check actual terrain below the aircraft, including the approach before touchdown.
function clearance(jet, p) {
    const x=Math.floor(p.x), z=Math.floor(p.z);
    const y=Math.floor(p.y+.001)-1;
    const dim=jet.dimension;
    const range=dim.heightRange;
    for (let i=0;i<=6;i++) {
        if (y-i<range.min || y-i>=range.max) continue;
        const block=dim.getBlock({x,y:y-i,z});
        if (!block) break;
        if (!block.isAir && !block.isLiquid) return p.y-(y-i+1);
    }
    return Infinity;
}

function instruments(player, state, measured, ready, jet, vertical) {
    const {lift:LIFT,run:RUN,slow:SLOW,label:name}=state.profile;
    const value=Math.round(measured);
    let label;
    if (state.airborne) {
        label=state.speed<SLOW ? "§e低速降下 ↑加速" : state.gearUp ? "§b巡航" : "§a車輪展開";
    } else if (state.braking) label=state.speed>0 ? "§e着陸  減速中" : "§e停止  スティックを戻す";
    else if (ready) label="§a離陸可  視点を上へ";
    else if (state.speed>=6 && state.speed<LIFT && state.roll<RUN) label="§f滑走 "+Math.floor(state.roll)+"/"+RUN+"  §e少し上を向く";
    else label="§f滑走 "+Math.floor(state.roll)+"/"+RUN+"  離陸 "+LIFT;
    const fuel=jet.getDynamicProperty?.("realship:fuel");
    const hdg=Math.round(state.heading+540)%360;
    if (vertical && state.airborne) label="§a垂直着陸  上を向いて上昇";
    player.onScreenDisplay.setActionBar("§b"+name+" §f"+value+" b/s  Y "+Math.round(jet.location.y)+"  "+hdg+"°  "+label+(fuel>0?"  §e燃料 "+Math.ceil(fuel/60)+"%":""));
}

function fly(jet, pilot, state) {
    const {lift:LIFT,run:RUN,max:MAX,slow:SLOW,accel:ACCEL,thrust,brake,climb,initial,turn}=state.profile;
    const carrier=jet.typeId==="realship:f35b";
    if ((carrier || jet.getDynamicProperty?.("realship:carrier")) && !launch(jet)) return;
    const deck=carrier && deckUnder(jet);
    const vertical=carrier && jet.getDynamicProperty("realship:vertical");
    const boosted=(jet.getDynamicProperty?.("realship:fuel")??0)>0;
    const p=jet.location, v=jet.getVelocity();
    const move=pilot.inputInfo.getMovementVector();
    const throttle=Math.abs(move.y)<.08 ? 0 : clamp(move.y,-1,1);
    const view=pilot.getViewDirection();
    const aim=pilot.getRotation().y;
    // Turn the flight path gradually, crossing the +/-180 boundary by the short arc.
    if (state.airborne && !vertical) {
        const delta=(aim-state.heading+540)%360-180;
        state.heading=(state.heading+clamp(delta,-turn,turn)+540)%360-180;
    } else state.heading=aim;
    const yaw=state.heading*Math.PI/180;
    const x=-Math.sin(yaw),z=Math.cos(yaw);
    const dx=p.x-state.last.x, dz=p.z-state.last.z;
    state.last=p;
    const distance=Math.hypot(dx,dz);
    const measured=distance*HZ;
    const forward=dx*x+dz*z;
    const height=deck ? deck.gap : clearance(jet,p);
    const grounded=!jet.isInWater && (deck || jet.isOnGround) && height<.16;
    let ready=false;
    state.tick++;
    if (state.airborne) {
        if (state.climbing>0) state.climbing--;
        if (jet.isInWater || (!state.climbing && grounded && v.y<=.01)) {
            jet.triggerEvent(deck?"realship:park":"realship:touchdown");
            if (carrier) jet.setDynamicProperty("realship:vertical",false);
            if (deck && vertical) state.speed=0;
            state.airborne=false;
            state.gearUp=false;
            state.braking=true;
            state.vy=0;
            state.roll=0;
        }
    }
    if (!state.airborne) {
        if (grounded && deck && !state.parked) {jet.triggerEvent("realship:park");state.parked=true;}
        if (!grounded && state.parked) {jet.triggerEvent("realship:release");state.parked=false;}
        if (!grounded) {
            // Dropping off the end of a runway, swimming or spawning in air
            // must not grant a takeoff. Leave gravity to the engine.
            state.roll=state.speed=0;
            state.drag=1;
            return;
        }
        if (state.braking && throttle<=0 && state.speed===0) state.braking=false;
        // Only count uninterrupted forward travel on solid ground. Reconcile
        // commanded speed after a collision so a wall cannot store throttle.
        if (forward<.015 || measured>MAX+4 || Math.abs(dx*z-dz*x)>.45) state.roll=0;
        else state.roll=Math.min(RUN,state.roll+forward);
        if (state.speed>3 && measured<state.speed*.48) {
            state.speed=Math.min(state.speed,measured);
            state.drag=1;
        } else if (state.speed>3 && forward>0 && measured<32) {
            // Some surfaces damp horizontal impulses before the next movement
            // sample. Estimate that loss from completed steps, never from time.
            const ratio=measured/(state.speed*state.drag);
            state.drag+=.22*(clamp(1/ratio,1,1.85)-state.drag);
        }
        let change=throttle>0 ? ACCEL*throttle : -5;
        if (throttle<0) change=HARD_BRAKE*throttle;
        if (state.braking) change=throttle<0 ? -HARD_BRAKE : -BRAKE;
        state.speed=clamp(state.speed+change/HZ,0,state.braking ? MAX : 26);
        ready=!state.braking && state.roll>=RUN && state.speed>=LIFT && forward*HZ>=LIFT && measured<=28;
        if (ready && view.y>.105 && throttle>=0) {
            jet.triggerEvent("realship:lift");
            state.airborne=true;
            state.drag=1;
            state.climbing=10;
            state.vy=initial;
        }
    } else {
        // Neutral stick preserves the current cruise speed. Slow flight sinks
        // even with the camera tilted up; it cannot hover.
        if (!vertical) state.speed=clamp(state.speed+throttle*(throttle>0 ? thrust*(boosted?10/7:1) : brake)/HZ,8,MAX);
        // A collision can stop travel even with full throttle. Do not let
        // commanded speed support a stationary airframe against a wall.
        if (!vertical && !state.climbing && measured<state.speed*.36) {
            state.speed=Math.max(8,measured);
        }
        const slow=state.speed<SLOW;
        const pitch=Math.abs(view.y)<.07 ? 0 : clamp(view.y,-.74,.74);
        const sink=1.65+2.75*clamp((SLOW-state.speed)/(SLOW-8),0,1);
        let target=slow ? Math.min(-sink,pitch*state.speed*climb) : pitch*state.speed*climb;
        if (vertical) {
            const goal=Math.max(0,throttle)*5;
            state.speed=Math.max(0,state.speed+clamp(goal-state.speed,-.85,.35));
            target=view.y>.16?view.y*4:-1.95;
        }
        if (state.climbing) target=Math.max(initial-1,target);
        state.vy+=clamp(target-state.vy,-.92,.92);
        if (height<4) state.vy=Math.max(-3.6,state.vy);
        if (p.y>jet.dimension.heightRange.max-5) state.vy=Math.min(0,state.vy);
        const retract=state.gearUp ? height>5 && state.speed>19 : height>6 && state.speed>22;
        if (retract!==state.gearUp) {
            jet.triggerEvent(retract ? "realship:gear_up" : "realship:gear_down");
            state.gearUp=retract;
        }
    }
    const speed=state.speed*state.drag/HZ;
    if (deck && !state.airborne) {
        jet.applyImpulse({x:x*speed-v.x,z:z*speed-v.z,y:clamp(-deck.gap,-.12,.12)-v.y});
        if (state.tick%5===1) instruments(pilot,state,measured,ready,jet,vertical);
        return;
    }
    jet.applyImpulse({x:x*speed-v.x,z:z*speed-v.z,y:state.airborne ? state.vy/HZ-v.y : Math.min(0,-v.y)});
    if (state.tick%5===1) instruments(pilot,state,measured,ready,jet,vertical);
}

system.runInterval(()=>{
    const active=new Set();
    for (const player of world.getAllPlayers()) {
        try {
            const jet=player.getComponent("minecraft:riding")?.entityRidingOn;
            if (!jet || !jet.typeId.startsWith("realship:") || !jets[kind(jet)]) continue;
            if (active.has(jet.id)) continue;
            last.set(jet.id,jet);
            active.add(jet.id);
            let s=states.get(jet.id);
            if (!s || s.pilot!==player.id) {
                s=start(jet,player);
                states.set(jet.id,s);
            }
            fly(jet,player,s);
        } catch(error) {
            if (system.currentTick%100===0) console.warn("Shiranami flight: "+error);
        }
    }
    for (const id of states.keys()) if (!active.has(id)) {
        const jet=last.get(id);
        states.delete(id);last.delete(id);
        try {
            if (!jet?.isValid()) continue;
            // Exit events may be skipped across a disconnect. Drop gravity-free
            // flight groups even when the aircraft was left above the runway.
            if (jet.getComponent("minecraft:variant")?.value>0) jet.triggerEvent("realship:touchdown");
            if (kind(jet)!=="f35b") continue;
            jet.setDynamicProperty("realship:vertical",false);
            const d=deckUnder(jet);
            if (d && d.gap<.75 && !hasCargo(d.ship)) attach(d.ship,jet);
        } catch(error) {console.warn("Joint recovery "+error);}
    }
},1);
