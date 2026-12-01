// Prints the film's sound events (src/sound.ts) as JSON, for audio/sfx.py.
// usage: npx esbuild tools/dump-sound.mts --bundle --platform=node --format=esm --loader:.json=json | node --input-type=module > out/events.json
import { EVENTS } from "../src/sound.ts";

console.log(JSON.stringify(EVENTS));
