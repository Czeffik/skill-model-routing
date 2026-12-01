import type { Equal, Expect } from "./assert";
import type { LatestStamp } from "./src/solution";

type Mutable = Expect<Equal<LatestStamp<["first", true, 9]>, 9>>; // check: last-element
type Empty = Expect<Equal<LatestStamp<[]>, null>>; // check: empty-tuple
type ReadonlyEmpty = Expect<Equal<LatestStamp<readonly []>, null>>; // check: readonly-empty
type Singleton = Expect<Equal<LatestStamp<readonly [{ readonly task: "x" }]>, { readonly task: "x" }>>; // check: readonly-single
type Readonly = Expect<Equal<LatestStamp<readonly [null, 4, "end"]>, "end">>; // check: readonly-mixed
const valid: LatestStamp<[true, 9]> = 9; // check: valid-last
const invalid: LatestStamp<[true, 9]> = true; // check: earlier-element rejects TS2322
