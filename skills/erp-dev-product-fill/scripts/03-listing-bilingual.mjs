import {loadJob, run} from "./guard.mjs";
await run(await loadJob(), "listing");
