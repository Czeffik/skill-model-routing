import type { Equal, Expect, FieldTypes } from "./assert";
import type { EventMap } from "./src/solution";

type Account = { type: "joined"; payload: { id: string } } | { type: "closed"; payload: 0 };
type Device = { type: "online"; payload: true } | { type: "seen"; payload: readonly [4, 8] };

type AccountFieldTypes = Expect<Equal<FieldTypes<EventMap<Account>>, { joined: { id: string }; closed: 0 }>>; // check: related-payloads
type DeviceFieldTypes = Expect<Equal<FieldTypes<EventMap<Device>>, { online: true; seen: readonly [4, 8] }>>; // check: unrelated-events
const valid: EventMap<Account> = { joined: { id: "alice" }, closed: 0 }; // check: valid-event
const invalid: EventMap<Account> = { joined: 0, closed: 0 }; // check: invalid-payload rejects TS2322
