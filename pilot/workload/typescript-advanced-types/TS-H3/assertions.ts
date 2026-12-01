import type { Equal, Expect } from "./assert";
import type { UserArgs } from "./src/solution";

type Search = (context: { user: string }, term: string, page: number) => string;
type Log = (context: symbol, message: string, severity?: 1 | 2) => void;
type Broadcast = (context: null, channel: number, ...messages: string[]) => void;

type Positional = Expect<Equal<UserArgs<Search>, [term: string, page: number]>>; // check: positional-tuple
type Context = Expect<Equal<UserArgs<(ctx: true) => 0>, []>>; // check: context-only
type WithOptional = Expect<Equal<UserArgs<Log>, [message: string, severity?: 1 | 2]>>; // check: optional-argument
type WithRest = Expect<Equal<UserArgs<Broadcast>, [channel: number, ...messages: string[]]>>; // check: rest-arguments
const valid: UserArgs<Broadcast> = [2, "a", "b"]; // check: valid-arguments
const invalid: UserArgs<Search> = [2, "a"]; // check: swapped-arguments rejects TS2322
