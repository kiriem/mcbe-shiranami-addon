// Purely visual deck displays. Each trail runs on the client and expires there.
import { ItemStack, MolangVariableMap, system, world } from "@minecraft/server";

const displays = [
    {key:"flare", delay:22},
    {key:"pulse", delay:20},
    {key:"comet", delay:36}
];
// Decorative origins on the three game models, in blocks from their pivots.
const decks = new Map([
    ["realship:shiranami", [12, 4.2, 0]],
    ["realship:asahi", [21, 5.34, 3.45]],
    ["realship:hayate", [6, 3.0, 0]]
]);
const active = new Set();

function canDisplay(player, ship) {
    if (!ship || !decks.has(ship.typeId)) return false;
    const ride = ship.getComponent("minecraft:rideable");
    return ride.getRiders()[ride.controllingSeat]?.id === player.id;
}

// Allocate each color independently so a full inventory can be retried later.
export function issueLights(player,ship) {
    if (!canDisplay(player,ship)) return "";
    const bag = player.getComponent("minecraft:inventory")?.container;
    if (!bag) return "";
    const present = new Set(), free = [];
    for (let slot=0;slot<bag.size;slot++) {
        const stack=bag.getItem(slot);
        if (stack) present.add(stack.typeId);
        else free.push(slot);
    }
    let added=0;
    for (const {key} of displays) {
        const id="realship:"+key, flag=id+"_issued";
        if (present.has(id) || player.getDynamicProperty(flag)) continue;
        if (!free.length) return "光の演出は空き枠を作って再乗艦";
        bag.setItem(free.shift(),new ItemStack(id,1));
        player.setDynamicProperty(flag,true);
        added++;
    }
    return added ? "光の演出を追加  持ち物から選択" : "";
}

function draw(ship,key,index) {
    const origin=ship.location;
    const [ahead,above,side]=decks.get(ship.typeId);
    const yaw=ship.getRotation().y*Math.PI/180;
    const x=-Math.sin(yaw), z=Math.cos(yaw);
    const p={x:origin.x+x*ahead+z*side,y:origin.y+above,z:origin.z+z*ahead-x*side};
    const vars=new MolangVariableMap();
    vars.setFloat("variable.rs_x",x);
    vars.setFloat("variable.rs_z",z);
    vars.setFloat("variable.rs_step",index%3);
    try {
        ship.dimension.spawnParticle("realship:"+key+"_star",p,vars);
        ship.dimension.spawnParticle("realship:"+key+"_trail",p,vars);
    } catch (error) {
        // An unloaded chunk can reject a particle. Never retry beyond the display.
        if (index===0) console.warn("Realship lights: "+error);
    }
}

function play(player,display) {
    if (player.typeId!=="minecraft:player") return;
    const ship=player.getComponent("minecraft:riding")?.entityRidingOn;
    if (!canDisplay(player,ship)) {
        player.onScreenDisplay.setActionBar("§eあたご・いずも・わかさの操縦席で使えます");
        return;
    }
    const {key,delay}=display;
    const token=ship.id+"/"+key;
    if (active.has(token)) return;
    active.add(token);
    system.runTimeout(()=>active.delete(token),delay);
    draw(ship,key,0);
    if (key==="pulse") {
        for (let i=1;i<6;i++) system.runTimeout(()=>{
            if (!active.has(token) || !player.isValid() || !ship.isValid()) return;
            const current=player.getComponent("minecraft:riding")?.entityRidingOn;
            if (current?.id===ship.id && canDisplay(player,current)) draw(current,key,i);
        },i*2);
    }
    player.startItemCooldown("realship_"+key,delay);
}

world.beforeEvents.worldInitialize.subscribe(({itemComponentRegistry})=>{
    for (const display of displays) {
        const use=({source})=>play(source,display);
        itemComponentRegistry.registerCustomComponent("realship:show_"+display.key,{onUse:use,onUseOn:use});
    }
});
