import type { Equal, Expect, FieldTypes } from "./assert";
import type { EnabledValues } from "./src/solution";

type Build = {
  source: { enabled: true; value: "main" };
  flags: { enabled: true; value: readonly [1, 2] };
  cache: { enabled: false; value: number };
};
interface Music {
  muted: { enabled: false; value: string };
  gain: { enabled: true; value: 7 };
  track: { enabled: true; value: { id: 2 } };
}

type Keys = Expect<Equal<keyof EnabledValues<Build>, "source" | "flags">>; // check: only-enabled
type Values = Expect<Equal<FieldTypes<EnabledValues<Build>>, { source: "main"; flags: readonly [1, 2] }>>; // check: per-key-values
type Other = Expect<Equal<FieldTypes<EnabledValues<Music>>, { gain: 7; track: { id: 2 } }>>; // check: unrelated-settings
type Empty = Expect<Equal<keyof EnabledValues<{ off: { enabled: false; value: 0 } }>, never>>; // check: all-disabled
const valid: EnabledValues<Music> = { gain: 7, track: { id: 2 } }; // check: valid-settings
const invalid: EnabledValues<Music> = { gain: 7, track: { id: 2 }, muted: "yes" }; // check: disabled-key rejects TS2353
