import {fileURLToPath} from "node:url";

export function addonPath(surface = false) {
    const name = surface ? "Realship-Joint-Surface-v2.9.0.mcaddon" : "Realship-Joint-v2.9.1.mcaddon";
    return fileURLToPath(new URL("../dist/" + name, import.meta.url));
}
