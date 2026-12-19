import {fileURLToPath} from "node:url";

export function addonPath(surface = false) {
    const name = surface ? "Realship-Joint-Surface-v2.9.2.mcaddon" : "Realship-Joint-v2.9.3.mcaddon";
    return fileURLToPath(new URL("../dist/" + name, import.meta.url));
}
