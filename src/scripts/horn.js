import { ItemStack, system, world } from "@minecraft/server";

const HORN = "realship:horn";
const ISSUED = "realship:horn_issued";
const COOLDOWN = 52;
const sounding = new Set();
const sounds = new Map([
    ["realship:asazuki","realship.horn.hayate"],["realship:mogami","realship.horn.shiranami"],["realship:osumi","realship.horn.asahi"],["realship:lcac","realship.horn.hayate"],["realship:shirase","realship.horn.asahi"],
    ["realship:shiranami", "realship.horn.shiranami"],
    ["realship:asahi", "realship.horn.asahi"],
    ["realship:hayate", "realship.horn.hayate"],
    ["realship:kuroshio", "realship.horn.kuroshio"]
]);

function pilotOf(ship) {
    const ride = ship.getComponent("minecraft:rideable");
    return ride.getRiders()[ride.controllingSeat];
}

// Called only when a new seat session starts. Leave the selected slot and
// every existing stack alone, including when the hotbar is full.
export function issueHorn(player, ship) {
    if (!sounds.has(ship.typeId) || pilotOf(ship)?.id !== player.id) return "";
    const bag = player.getComponent("minecraft:inventory")?.container;
    if (!bag) return "";
    let slot = -1, empty = -1;
    for (let i=0; i<bag.size; i++) {
        const stack = bag.getItem(i);
        if (stack?.typeId === HORN) { slot = i; break; }
        if (!stack && (empty === -1 || i === player.selectedSlotIndex)) empty = i;
    }
    if (slot === -1) {
        if (player.getDynamicProperty(ISSUED)) return "汽笛は銅インゴット＋石のボタン";
        if (empty === -1) return "空き枠を作って再乗艦で汽笛を入手";
        slot = empty;
        bag.setItem(slot, new ItemStack(HORN, 1));
        player.setDynamicProperty(ISSUED, true);
    }
    if (slot >= 9) return "持ち物の汽笛をホットバーへ";
    return slot === player.selectedSlotIndex ? "「汽笛」を押す" : "汽笛はホットバーの" + (slot+1) + "番";
}

function soundHorn({source:player}) {
    if (player.typeId !== "minecraft:player") return;
    const ship = player.getComponent("minecraft:riding")?.entityRidingOn;
    const event = ship && sounds.get(ship.typeId);
    if (!event || pilotOf(ship)?.id !== player.id) {
        player.onScreenDisplay.setActionBar("§e艦艇の操縦席で使えます");
        return;
    }
    const id = ship.id;
    if (sounding.has(id)) return;
    sounding.add(id);
    system.runTimeout(() => sounding.delete(id), COOLDOWN);
    // Play locally so that at full speed the pilot never outruns the sound.
    player.playSound(event, {volume:.74});
    player.startItemCooldown("realship_horn", COOLDOWN);
    const origin = ship.location;
    for (const other of world.getAllPlayers()) {
        if (other.id === player.id || other.dimension.id !== ship.dimension.id) continue;
        const p = other.location;
        const distance = Math.hypot(p.x-origin.x, p.y-origin.y, p.z-origin.z);
        if (distance < 80) other.playSound(event, {volume:.74*(1-distance/80)**2});
    }
}

world.beforeEvents.worldInitialize.subscribe(({itemComponentRegistry}) => {
    itemComponentRegistry.registerCustomComponent("realship:sound_horn", {
        onUse: soundHorn,
        onUseOn: soundHorn
    });
});
