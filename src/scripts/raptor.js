// Arcade flight controller. Speeds are in blocks/second, distances in blocks.
import { system, world } from "@minecraft/server";

import { deckUnder,launch,kind,attach,hasCargo } from "./dock.js";
const jets={f22:"F-22",f35b:"F-35B",blue:"T-4",f15j:"F-15J"};
const last=new Map();
const HZ = 20;
const LIFT = 18, RUN = 9, MAX = 48, SLOW = 13;
// The cockpit sits about 8 blocks ahead of the tail. Leave space for the
// whole model on a 20-block strip, including one tick of forward travel.
const ACCEL = 20, BRAKE = 22, HARD_BRAKE = 30;
const states = new Map();
const clamp = (x,lo,hi) => Math.max(lo,Math.min(hi,x));

function start(jet, pilot) {
    const mode = jet.getComponent("minecraft:variant")?.value ?? 0;
    const v = jet.getVelocity();
    return {pilot:pilot.id, last:jet.location, speed:mode ? clamp(HZ*Math.hypot(v.x,v.z),8,MAX) : 0,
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
    const value=Math.round(measured);
    let label;
    if (state.airborne) {
        label=state.speed<SLOW ? "§e低速降下 ↑加速" : state.gearUp ? "§b巡航" : "§a車輪展開";
    } else if (state.braking) label=state.speed>0 ? "§e着陸  減速中" : "§e停止  スティックを戻す";
    else if (ready) label="§a離陸可  視点を上へ";
    else if (state.speed>=6 && state.speed<LIFT && state.roll<RUN) label="§f滑走 "+Math.floor(state.roll)+"/"+RUN+"  §e少し上を向く";
    else label="§f滑走 "+Math.floor(state.roll)+"/"+RUN+"  離陸 "+LIFT;
    const fuel=jet.getDynamicProperty?.("realship:fuel");
    const hdg=Math.round(player.getRotation().y+540)%360;
    if (vertical && state.airborne) label="§a垂直着陸  上を向いて上昇";
    player.onScreenDisplay.setActionBar("§b"+jets[kind(jet)]+" §f"+value+" b/s  Y "+Math.round(jet.location.y)+"  "+hdg+"°  "+label+(fuel>0?"  §e燃料 "+Math.ceil(fuel/60)+"%":""));
}

function fly(jet, pilot, state) {
    const carrier=jet.typeId==="realship:f35b";
    if (carrier && !launch(jet)) return;
    const deck=carrier && deckUnder(jet);
    const vertical=carrier && jet.getDynamicProperty("realship:vertical");
    const boosted=(jet.getDynamicProperty?.("realship:fuel")??0)>0;
    const p=jet.location, v=jet.getVelocity();
    const move=pilot.inputInfo.getMovementVector();
    const throttle=Math.abs(move.y)<.08 ? 0 : clamp(move.y,-1,1);
    const view=pilot.getViewDirection();
    const yaw=pilot.getRotation().y*Math.PI/180;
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
            state.vy=6;
        }
    } else {
        // Neutral stick preserves the current cruise speed. Slow flight sinks
        // even with the camera tilted up; it cannot hover.
        if (!vertical) state.speed=clamp(state.speed+throttle*(throttle>0 ? (boosted?10:7) : 11)/HZ,8,MAX);
        const slow=state.speed<SLOW;
        const pitch=Math.abs(view.y)<.07 ? 0 : clamp(view.y,-.74,.74);
        let target=slow ? -3.6 : pitch*state.speed*.65;
        if (vertical) {
            const goal=Math.max(0,throttle)*5;
            state.speed=Math.max(0,state.speed+clamp(goal-state.speed,-.85,.35));
            target=view.y>.16?view.y*4:-1.95;
        }
        if (state.climbing) target=Math.max(5,target);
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
            if (kind(jet)==="f35b") last.set(jet.id,jet);
            active.add(jet.id);
            let s=states.get(jet.id);
            if (!s || s.pilot!==player.id) {
                s=start(jet,player);
                states.set(jet.id,s);
            }
            fly(jet,player,s);
        } catch(error) {
            if (system.currentTick%100===0) console.warn("Realship F-22: "+error);
        }
    }
    for (const id of states.keys()) if (!active.has(id)) {
        const jet=last.get(id);
        states.delete(id);last.delete(id);
        try {
            if (!jet?.isValid()) continue;
            const d=deckUnder(jet);
            if (d && d.gap<.75 && !hasCargo(d.ship)) attach(d.ship,jet);
        } catch(error) {console.warn("Joint recovery "+error);}
    }
},1);
